"""
Unit tests for all Specialist Agents.
Tests domain-specific functionality for each specialist.
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
import json


class TestAccountSpecialist:
    """Tests for Account Specialist Agent."""
    
    @pytest.fixture
    def account_agent(self, mock_langchain_bedrock):
        """Create account specialist instance."""
        from backend.agents.specialists import AccountSpecialist
        return AccountSpecialist()
    
    def test_initialization(self, account_agent):
        """Test account specialist initializes correctly."""
        assert account_agent.agent_type == "account"
        assert "account" in account_agent._get_system_prompt().lower()
    
    @pytest.mark.asyncio
    async def test_handle_account_inquiry(self, mock_langchain_bedrock):
        """Test handling account inquiry."""
        from backend.agents.specialists import AccountSpecialist
        
        agent = AccountSpecialist()
        
        # Mock the LLM response
        mock_response = MagicMock()
        mock_response.content = "I can help you with your account access. Let me verify your identity first."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "I can't log into my account",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None
        assert result.agent_name is not None
    
    @pytest.mark.asyncio
    async def test_account_tools_available(self, account_agent):
        """Test account specialist has required tools."""
        from backend.agents.tools import ACCOUNT_TOOLS
        
        assert len(ACCOUNT_TOOLS) > 0
        tool_names = [t.name for t in ACCOUNT_TOOLS]
        
        # Check for actual tools defined in the implementation
        expected_tools = ["initiate_password_reset", "update_user_profile", "get_account_status", "manage_2fa_settings"]
        assert any(t in tool_names for t in expected_tools)


class TestTransactionSpecialist:
    """Tests for Transaction Specialist Agent."""
    
    @pytest.fixture
    def transaction_agent(self, mock_langchain_bedrock):
        """Create transaction specialist instance."""
        from backend.agents.specialists import TransactionSpecialist
        return TransactionSpecialist()
    
    def test_initialization(self, transaction_agent):
        """Test transaction specialist initializes correctly."""
        assert transaction_agent.agent_type == "transaction"
    
    @pytest.mark.asyncio
    async def test_handle_payment_inquiry(self, mock_langchain_bedrock):
        """Test handling payment inquiry."""
        from backend.agents.specialists import TransactionSpecialist
        
        agent = TransactionSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "I can see your payment is currently pending. This typically takes 1-3 business days."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "Why is my payment still pending?",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestFraudSpecialist:
    """Tests for Fraud Prevention Specialist Agent."""
    
    @pytest.fixture
    def fraud_agent(self, mock_langchain_bedrock):
        """Create fraud specialist instance."""
        from backend.agents.specialists import FraudSpecialist
        return FraudSpecialist()
    
    def test_initialization(self, fraud_agent):
        """Test fraud specialist initializes correctly."""
        assert fraud_agent.agent_type == "fraud"
    
    @pytest.mark.asyncio
    async def test_handle_fraud_report(self, mock_langchain_bedrock):
        """Test handling fraud report with high urgency."""
        from backend.agents.specialists import FraudSpecialist
        
        agent = FraudSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "I'm immediately blocking your card and flagging these transactions for investigation."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "Someone is using my card! I see charges I didn't make!",
            context={"user_id": "test_123", "urgency": "high"}
        )
        
        assert result.content is not None


class TestInvestmentSpecialist:
    """Tests for Investment Specialist Agent."""
    
    @pytest.fixture
    def investment_agent(self, mock_langchain_bedrock):
        """Create investment specialist instance."""
        from backend.agents.specialists import InvestmentSpecialist
        return InvestmentSpecialist()
    
    def test_initialization(self, investment_agent):
        """Test investment specialist initializes correctly."""
        assert investment_agent.agent_type == "investment"
    
    @pytest.mark.asyncio
    async def test_handle_portfolio_inquiry(self, mock_langchain_bedrock):
        """Test handling portfolio inquiry."""
        from backend.agents.specialists import InvestmentSpecialist
        
        agent = InvestmentSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "Your portfolio has grown 12% this quarter. Would you like a detailed breakdown?"
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "How is my investment portfolio doing?",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestLoanSpecialist:
    """Tests for Loan Specialist Agent."""
    
    @pytest.fixture
    def loan_agent(self, mock_langchain_bedrock):
        """Create loan specialist instance."""
        from backend.agents.specialists import LoanSpecialist
        return LoanSpecialist()
    
    def test_initialization(self, loan_agent):
        """Test loan specialist initializes correctly."""
        assert loan_agent.agent_type == "loan"
    
    @pytest.mark.asyncio
    async def test_handle_loan_inquiry(self, mock_langchain_bedrock):
        """Test handling loan inquiry."""
        from backend.agents.specialists import LoanSpecialist
        
        agent = LoanSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "Based on your profile, you may qualify for a home loan with rates starting at 6.5%."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "I'm interested in getting a home loan",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestInsuranceSpecialist:
    """Tests for Insurance Specialist Agent."""
    
    @pytest.fixture
    def insurance_agent(self, mock_langchain_bedrock):
        """Create insurance specialist instance."""
        from backend.agents.specialists import InsuranceSpecialist
        return InsuranceSpecialist()
    
    def test_initialization(self, insurance_agent):
        """Test insurance specialist initializes correctly."""
        assert insurance_agent.agent_type == "insurance"
    
    @pytest.mark.asyncio
    async def test_handle_coverage_inquiry(self, mock_langchain_bedrock):
        """Test handling coverage inquiry."""
        from backend.agents.specialists import InsuranceSpecialist
        
        agent = InsuranceSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "Your current plan covers hospitalization up to $500,000 with a $1,000 deductible."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "What does my insurance cover?",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestTechnicalSpecialist:
    """Tests for Technical Support Specialist Agent."""
    
    @pytest.fixture
    def technical_agent(self, mock_langchain_bedrock):
        """Create technical specialist instance."""
        from backend.agents.specialists import TechnicalSpecialist
        return TechnicalSpecialist()
    
    def test_initialization(self, technical_agent):
        """Test technical specialist initializes correctly."""
        assert technical_agent.agent_type == "technical"
    
    @pytest.mark.asyncio
    async def test_handle_app_issue(self, mock_langchain_bedrock):
        """Test handling app issue."""
        from backend.agents.specialists import TechnicalSpecialist
        
        agent = TechnicalSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "Let's try clearing the app cache. Go to Settings > Apps > Clear Cache."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "The mobile app keeps crashing when I try to check my balance",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestBillingSpecialist:
    """Tests for Billing Specialist Agent."""
    
    @pytest.fixture
    def billing_agent(self, mock_langchain_bedrock):
        """Create billing specialist instance."""
        from backend.agents.specialists import BillingSpecialist
        return BillingSpecialist()
    
    def test_initialization(self, billing_agent):
        """Test billing specialist initializes correctly."""
        assert billing_agent.agent_type == "billing"
    
    @pytest.mark.asyncio
    async def test_handle_billing_dispute(self, mock_langchain_bedrock):
        """Test handling billing dispute."""
        from backend.agents.specialists import BillingSpecialist
        
        agent = BillingSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "I see the duplicate charge. I've initiated a refund which will appear in 3-5 days."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "I was charged twice for the same transaction",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestComplianceSpecialist:
    """Tests for Compliance Specialist Agent."""
    
    @pytest.fixture
    def compliance_agent(self, mock_langchain_bedrock):
        """Create compliance specialist instance."""
        from backend.agents.specialists import ComplianceSpecialist
        return ComplianceSpecialist()
    
    def test_initialization(self, compliance_agent):
        """Test compliance specialist initializes correctly."""
        assert compliance_agent.agent_type == "compliance"
    
    @pytest.mark.asyncio
    async def test_handle_compliance_inquiry(self, mock_langchain_bedrock):
        """Test handling compliance inquiry."""
        from backend.agents.specialists import ComplianceSpecialist
        
        agent = ComplianceSpecialist()
        
        mock_response = MagicMock()
        mock_response.content = "For international transfers over $10,000, we require additional documentation per regulatory requirements."
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke(
            "What documents do I need for a large international transfer?",
            context={"user_id": "test_123"}
        )
        
        assert result.content is not None


class TestSpecialistCommonBehavior:
    """Tests for common specialist behavior."""
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("specialist_class", [
        "AccountSpecialist",
        "TransactionSpecialist",
        "FraudSpecialist",
        "InvestmentSpecialist",
        "LoanSpecialist",
        "InsuranceSpecialist",
        "TechnicalSpecialist",
        "BillingSpecialist",
        "ComplianceSpecialist",
    ])
    async def test_all_specialists_return_required_fields(
        self,
        mock_langchain_bedrock,
        specialist_class
    ):
        """Test all specialists return required response fields."""
        from backend.agents import specialists
        
        agent_class = getattr(specialists, specialist_class)
        agent = agent_class()
        
        mock_response = MagicMock()
        mock_response.content = "Test response"
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        result = await agent.invoke("Test query", context={"user_id": "test"})
        
        # All specialists should return AgentResponse with these fields
        assert result.content is not None
        assert result.agent_name is not None
        assert result.agent_role is not None
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("specialist_class", [
        "AccountSpecialist",
        "TransactionSpecialist",
        "FraudSpecialist",
        "InvestmentSpecialist",
        "LoanSpecialist",
        "InsuranceSpecialist",
        "TechnicalSpecialist",
        "BillingSpecialist",
        "ComplianceSpecialist",
    ])
    async def test_all_specialists_handle_context(
        self,
        mock_langchain_bedrock,
        specialist_class
    ):
        """Test all specialists properly use context."""
        from backend.agents import specialists
        
        agent_class = getattr(specialists, specialist_class)
        agent = agent_class()
        
        mock_response = MagicMock()
        mock_response.content = "Personalized response for Test User"
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        context = {
            "user_id": "test_123",
            "user_name": "Test User",
            "session_id": "session_456",
            "sentiment": {"sentiment": "neutral", "urgency": "low"}
        }
        
        result = await agent.invoke("Test query", context=context)
        
        # Should not raise and should return response
        assert result is not None
        assert result.content is not None
