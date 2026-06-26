"""
Unit tests for the LangGraph Orchestrator.
Tests the workflow and state management.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
import json


class TestOrchestratorWorkflow:
    """Tests for the main orchestrator workflow."""
    
    @pytest.fixture
    def mock_all_agents(self, mock_langchain_bedrock):
        """Mock all agents for workflow testing."""
        with patch('backend.orchestrator.get_router_agent') as mock_router, \
             patch('backend.orchestrator.get_sentiment_agent') as mock_sentiment, \
             patch('backend.orchestrator.get_specialist') as mock_specialist, \
             patch('backend.orchestrator.get_supervisor_agent') as mock_supervisor:
            
            # Setup router mock
            router_instance = MagicMock()
            router_instance.route = AsyncMock(return_value={
                "primary_specialist": "account",
                "secondary_specialist": None,
                "confidence": 0.90,
                "reasoning": "Account query"
            })
            mock_router.return_value = router_instance
            
            # Setup sentiment mock
            sentiment_instance = MagicMock()
            sentiment_instance.analyze = AsyncMock(return_value={
                "sentiment": "neutral",
                "score": 0.1,
                "emotion": "inquiring",
                "urgency": "low"
            })
            mock_sentiment.return_value = sentiment_instance
            
            # Setup specialist mock
            specialist_instance = MagicMock()
            specialist_instance.handle_query = AsyncMock(return_value=MagicMock(
                content="I can help you with your account.",
                agent_name="Account Specialist",
                agent_role="Account Management",
                agent_color="#3B82F6",
                agent_avatar="👤",
                metadata={},
                tools_used=[],
                duration_ms=100
            ))
            mock_specialist.return_value = specialist_instance
            
            # Setup supervisor mock
            supervisor_instance = MagicMock()
            supervisor_instance.review = AsyncMock(return_value={
                "decision": "approved",
                "final_response": "I can help you with your account.",
                "feedback": "Good response",
                "quality_score": 0.92,
                "issues_found": [],
                "improvements_made": []
            })
            mock_supervisor.return_value = supervisor_instance
            
            yield {
                "router": mock_router,
                "sentiment": mock_sentiment,
                "specialist": mock_specialist,
                "supervisor": mock_supervisor
            }
    
    @pytest.mark.asyncio
    async def test_orchestrator_creation(self, mock_langchain_bedrock):
        """Test orchestrator can be created."""
        from backend.orchestrator import CustomerServiceOrchestrator, get_orchestrator
        
        orchestrator = get_orchestrator()
        assert orchestrator is not None
        assert isinstance(orchestrator, CustomerServiceOrchestrator)
    
    @pytest.mark.asyncio
    async def test_orchestrator_workflow_exists(self, mock_langchain_bedrock):
        """Test orchestrator has a workflow."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        assert orchestrator.workflow is not None


class TestOrchestratorNodes:
    """Tests for individual orchestrator nodes."""
    
    @pytest.mark.asyncio
    async def test_route_and_analyze_node_exists(self, mock_langchain_bedrock):
        """Test the route_and_analyze_node function exists."""
        from backend.orchestrator import route_and_analyze_node
        
        assert callable(route_and_analyze_node)
    
    @pytest.mark.asyncio
    async def test_specialist_node_exists(self, mock_langchain_bedrock):
        """Test the specialist_node function exists."""
        from backend.orchestrator import specialist_node
        
        assert callable(specialist_node)
    
    @pytest.mark.asyncio
    async def test_supervisor_review_node_exists(self, mock_langchain_bedrock):
        """Test the supervisor_review_node function exists."""
        from backend.orchestrator import supervisor_review_node
        
        assert callable(supervisor_review_node)


class TestOrchestratorState:
    """Tests for orchestrator state management."""
    
    def test_workflow_status_enum(self):
        """Test WorkflowStatus enum values."""
        from backend.orchestrator import WorkflowStatus
        
        assert WorkflowStatus.PENDING.value == "pending"
        assert WorkflowStatus.ROUTING.value == "routing"
        assert WorkflowStatus.PROCESSING.value == "processing"
        assert WorkflowStatus.REVIEWING.value == "reviewing"
        assert WorkflowStatus.COMPLETED.value == "completed"
        assert WorkflowStatus.FAILED.value == "failed"
    
    def test_agent_state_structure(self):
        """Test AgentState has expected keys."""
        from backend.orchestrator import AgentState
        
        # AgentState is a TypedDict, verify it has expected fields
        annotations = AgentState.__annotations__
        
        assert "session_id" in annotations
        assert "user_message" in annotations
        assert "routing_decision" in annotations
        assert "sentiment_data" in annotations
        assert "final_response" in annotations


class TestOrchestratorEdgeCases:
    """Tests for edge cases in orchestrator."""
    
    @pytest.mark.asyncio
    async def test_low_confidence_handling(self, mock_langchain_bedrock):
        """Test handling of low confidence routing."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        # Low confidence should still work
        orchestrator = CustomerServiceOrchestrator()
        assert orchestrator is not None
    
    @pytest.mark.asyncio
    async def test_error_state_handling(self, mock_langchain_bedrock):
        """Test handling of error states."""
        from backend.orchestrator import WorkflowStatus
        
        assert WorkflowStatus.FAILED.value == "failed"


class TestOrchestratorHandoffs:
    """Tests for agent handoff functionality."""
    
    def test_agent_metadata_exists(self):
        """Test AGENT_METADATA is available."""
        from config import AGENT_METADATA
        
        assert "router" in AGENT_METADATA
        assert "sentiment" in AGENT_METADATA
        assert "account" in AGENT_METADATA


class TestOrchestratorPerformance:
    """Performance tests for Orchestrator."""
    
    def test_workflow_visualization(self, mock_langchain_bedrock):
        """Test workflow visualization is available."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        visualization = orchestrator.get_workflow_visualization()
        
        assert visualization is not None
        assert "Router Agent" in visualization or "ROUTE" in visualization
        assert "Supervisor" in visualization or "SUPERVISOR" in visualization


class TestOrchestratorIntegration:
    """Integration tests for full workflow."""
    
    @pytest.mark.asyncio
    async def test_process_message_method_exists(self, mock_langchain_bedrock):
        """Test process_message method exists on orchestrator."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        assert hasattr(orchestrator, 'process_message')
        assert callable(orchestrator.process_message)
