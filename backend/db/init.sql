-- =====================================================
-- Multi-Specialist Customer Service System
-- Database Initialization Script
-- =====================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- Sessions Table
-- Stores active and historical chat sessions
-- =====================================================
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id VARCHAR(255) NOT NULL,
    user_name VARCHAR(255) NOT NULL,
    channel VARCHAR(50) NOT NULL DEFAULT 'web',
    token TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Indexes for sessions
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);
CREATE INDEX IF NOT EXISTS idx_sessions_created_at ON sessions(created_at DESC);

-- =====================================================
-- Messages Table
-- Stores all chat messages with sentiment data
-- =====================================================
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    sender_type VARCHAR(20) NOT NULL, -- 'user', 'agent', 'system'
    sender_name VARCHAR(100) NOT NULL,
    content TEXT NOT NULL,
    sentiment_data JSONB DEFAULT NULL,
    agent_metadata JSONB DEFAULT NULL, -- stores agent color, avatar, etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for messages
CREATE INDEX IF NOT EXISTS idx_messages_session_id ON messages(session_id);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at);
CREATE INDEX IF NOT EXISTS idx_messages_sender_type ON messages(sender_type);

-- =====================================================
-- Agent Handoffs Table
-- Tracks agent-to-agent transitions
-- =====================================================
CREATE TABLE IF NOT EXISTS agent_handoffs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    from_agent VARCHAR(100) NOT NULL,
    to_agent VARCHAR(100) NOT NULL,
    reason TEXT,
    confidence DECIMAL(3,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for handoffs
CREATE INDEX IF NOT EXISTS idx_handoffs_session_id ON agent_handoffs(session_id);

-- =====================================================
-- Supervisor Reviews Table
-- Tracks supervisor approval/rejection of responses
-- =====================================================
CREATE TABLE IF NOT EXISTS supervisor_reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    message_id UUID NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    specialist_agent VARCHAR(100) NOT NULL,
    original_response TEXT NOT NULL,
    final_response TEXT NOT NULL,
    status VARCHAR(20) NOT NULL, -- 'approved', 'rejected', 'modified'
    feedback TEXT,
    reviewed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for reviews
CREATE INDEX IF NOT EXISTS idx_reviews_session_id ON supervisor_reviews(session_id);
CREATE INDEX IF NOT EXISTS idx_reviews_status ON supervisor_reviews(status);

-- =====================================================
-- Performance Metrics Table
-- Tracks response times for calibration
-- =====================================================
CREATE TABLE IF NOT EXISTS performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    message_id UUID REFERENCES messages(id) ON DELETE CASCADE,
    metric_type VARCHAR(50) NOT NULL, -- 'router_decision', 'specialist_response', 'supervisor_review', 'total_response'
    duration_ms INTEGER NOT NULL,
    agent_name VARCHAR(100),
    metadata JSONB DEFAULT '{}'::jsonb,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for metrics
CREATE INDEX IF NOT EXISTS idx_metrics_session_id ON performance_metrics(session_id);
CREATE INDEX IF NOT EXISTS idx_metrics_type ON performance_metrics(metric_type);
CREATE INDEX IF NOT EXISTS idx_metrics_recorded_at ON performance_metrics(recorded_at DESC);

-- =====================================================
-- Knowledge Base Documents Table
-- For tracking what's indexed in Qdrant
-- =====================================================
CREATE TABLE IF NOT EXISTS knowledge_documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    qdrant_point_id VARCHAR(255),
    embedding_model VARCHAR(100) DEFAULT 'amazon.titan-embed-text-v1',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for knowledge documents
CREATE INDEX IF NOT EXISTS idx_knowledge_category ON knowledge_documents(category);

-- =====================================================
-- Chat History View
-- Aggregated view for GET /history/{user_id} endpoint
-- =====================================================
CREATE OR REPLACE VIEW chat_history AS
SELECT 
    s.id AS session_id,
    s.user_id,
    s.user_name,
    s.channel,
    s.status,
    s.created_at AS started_at,
    s.ended_at,
    COALESCE(
        json_agg(
            json_build_object(
                'id', m.id,
                'sender_type', m.sender_type,
                'sender_name', m.sender_name,
                'content', m.content,
                'sentiment', m.sentiment_data,
                'timestamp', m.created_at
            ) ORDER BY m.created_at
        ) FILTER (WHERE m.id IS NOT NULL),
        '[]'::json
    ) AS messages,
    COUNT(m.id) AS message_count
FROM sessions s
LEFT JOIN messages m ON s.id = m.session_id
GROUP BY s.id, s.user_id, s.user_name, s.channel, s.status, s.created_at, s.ended_at;

-- =====================================================
-- Insert default knowledge base categories
-- =====================================================
INSERT INTO knowledge_documents (title, content, category) VALUES
    ('Account Security Best Practices', 'Guidelines for keeping your account secure including 2FA setup and password policies.', 'account_management'),
    ('Transaction Dispute Process', 'Step-by-step guide for disputing unauthorized transactions.', 'billing'),
    ('Fraud Prevention Tips', 'Common fraud schemes and how to protect yourself.', 'fraud_prevention'),
    ('Investment Disclaimer', 'Important information about investment risks and our advisory limitations.', 'investment'),
    ('Loan Application Requirements', 'Documentation needed for loan applications.', 'loans'),
    ('Insurance Claim Filing', 'How to file insurance claims and required documentation.', 'insurance'),
    ('Technical Troubleshooting', 'Common technical issues and their solutions.', 'technical_support'),
    ('Fee Structure Explanation', 'Breakdown of all fees and when they apply.', 'billing'),
    ('Regulatory Compliance Info', 'Information about financial regulations we comply with.', 'compliance'),
    ('Privacy Policy Summary', 'Summary of how we handle and protect your data.', 'compliance')
ON CONFLICT DO NOTHING;

-- =====================================================
-- Function to update updated_at timestamp
-- =====================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for knowledge_documents
DROP TRIGGER IF EXISTS update_knowledge_documents_updated_at ON knowledge_documents;
CREATE TRIGGER update_knowledge_documents_updated_at
    BEFORE UPDATE ON knowledge_documents
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- Grant permissions (adjust user as needed)
-- =====================================================
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO customer_service_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO customer_service_user;
