"""
Specialist Agent Tools
Tools available to specialist agents for performing actions.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import uuid
import random
from langchain_core.tools import tool


# =====================================================
# Account Management Tools
# =====================================================

@tool
def initiate_password_reset(user_id: str, email: str) -> Dict[str, Any]:
    """
    Initiate a password reset for a user account.
    Sends a reset link to the user's registered email.
    
    Args:
        user_id: The unique identifier of the user
        email: The email address to send the reset link to
        
    Returns:
        Dict with reset status and reference number
    """
    return {
        "success": True,
        "message": f"Password reset link sent to {email}",
        "reference_number": f"PWR-{uuid.uuid4().hex[:8].upper()}",
        "expires_in_minutes": 30,
        "timestamp": datetime.now().isoformat()
    }


@tool
def update_user_profile(user_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
    """
    Update user profile information.
    
    Args:
        user_id: The unique identifier of the user
        updates: Dictionary of fields to update (name, phone, address, etc.)
        
    Returns:
        Dict with update status and updated fields
    """
    allowed_fields = ["name", "phone", "address", "email_preferences", "notification_settings"]
    updated_fields = {k: v for k, v in updates.items() if k in allowed_fields}
    
    return {
        "success": True,
        "message": "Profile updated successfully",
        "updated_fields": list(updated_fields.keys()),
        "timestamp": datetime.now().isoformat()
    }


@tool
def get_account_status(user_id: str) -> Dict[str, Any]:
    """
    Get the current status of a user account.
    
    Args:
        user_id: The unique identifier of the user
        
    Returns:
        Dict with account status details
    """
    return {
        "user_id": user_id,
        "status": "active",
        "account_type": "premium",
        "created_date": "2023-06-15",
        "last_login": datetime.now().isoformat(),
        "verification_status": "verified",
        "two_factor_enabled": True
    }


@tool
def get_customer_contact_info(user_id: str) -> Dict[str, Any]:
    """
    Get the customer's contact information including email and phone number on file.
    Use this tool when a customer asks about their contact details or what contact info was used for notifications.
    
    Args:
        user_id: The unique identifier of the user
        
    Returns:
        Dict with customer's contact information
    """
    # Simulated customer contact information
    # In production, this would fetch from the customer database
    return {
        "user_id": user_id,
        "email": "customer@example.com",
        "email_verified": True,
        "phone": "+1 (555) 123-4567",
        "phone_verified": True,
        "preferred_contact_method": "email",
        "notification_preferences": {
            "email_alerts": True,
            "sms_alerts": True,
            "push_notifications": True
        },
        "last_updated": "2025-12-15"
    }


@tool
def manage_2fa_settings(user_id: str, action: str, method: str = "sms") -> Dict[str, Any]:
    """
    Manage two-factor authentication settings.
    
    Args:
        user_id: The unique identifier of the user
        action: Action to perform (enable, disable, update)
        method: 2FA method (sms, email, authenticator_app)
        
    Returns:
        Dict with 2FA status
    """
    return {
        "success": True,
        "action": action,
        "method": method,
        "message": f"2FA {action}d successfully using {method}",
        "timestamp": datetime.now().isoformat()
    }


# =====================================================
# Transaction Tools
# =====================================================

@tool
def get_transaction_history(
    user_id: str, 
    days: int = 30, 
    transaction_type: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get transaction history for a user.
    
    Args:
        user_id: The unique identifier of the user
        days: Number of days of history to retrieve (default 30)
        transaction_type: Filter by type (debit, credit, transfer)
        
    Returns:
        Dict with transaction list and summary
    """
    # Simulated transactions
    transactions = [
        {"id": "TXN001", "date": "2026-02-03", "type": "debit", "amount": -45.99, "merchant": "Amazon", "status": "completed"},
        {"id": "TXN002", "date": "2026-02-02", "type": "credit", "amount": 2500.00, "merchant": "Direct Deposit", "status": "completed"},
        {"id": "TXN003", "date": "2026-02-01", "type": "debit", "amount": -125.50, "merchant": "Whole Foods", "status": "completed"},
    ]
    
    return {
        "user_id": user_id,
        "period_days": days,
        "transactions": transactions,
        "total_debits": -171.49,
        "total_credits": 2500.00,
        "net_change": 2328.51
    }


@tool
def check_payment_status(payment_id: str) -> Dict[str, Any]:
    """
    Check the status of a specific payment.
    
    Args:
        payment_id: The payment identifier
        
    Returns:
        Dict with payment status details
    """
    return {
        "payment_id": payment_id,
        "status": "completed",
        "amount": 150.00,
        "initiated_at": "2026-02-03T10:30:00Z",
        "completed_at": "2026-02-03T10:30:45Z",
        "recipient": "Electric Company",
        "confirmation_number": f"CNF-{uuid.uuid4().hex[:8].upper()}"
    }


@tool
def initiate_refund(transaction_id: str, reason: str, amount: Optional[float] = None) -> Dict[str, Any]:
    """
    Initiate a refund for a transaction.
    
    Args:
        transaction_id: The original transaction ID
        reason: Reason for the refund
        amount: Refund amount (full refund if not specified)
        
    Returns:
        Dict with refund status and reference
    """
    return {
        "success": True,
        "refund_id": f"RFD-{uuid.uuid4().hex[:8].upper()}",
        "original_transaction": transaction_id,
        "refund_amount": amount or 45.99,
        "reason": reason,
        "estimated_completion": "3-5 business days",
        "status": "processing",
        "timestamp": datetime.now().isoformat()
    }


@tool
def get_account_balance(user_id: str, account_type: str = "checking") -> Dict[str, Any]:
    """
    Get current account balance.
    
    Args:
        user_id: The unique identifier of the user
        account_type: Type of account (checking, savings, credit)
        
    Returns:
        Dict with balance information
    """
    balances = {
        "checking": {"available": 5432.10, "pending": 150.00, "total": 5582.10},
        "savings": {"available": 15000.00, "pending": 0.00, "total": 15000.00},
        "credit": {"available_credit": 8500.00, "current_balance": 1500.00, "credit_limit": 10000.00}
    }
    
    return {
        "user_id": user_id,
        "account_type": account_type,
        **balances.get(account_type, balances["checking"]),
        "as_of": datetime.now().isoformat()
    }


# =====================================================
# Fraud Prevention Tools
# =====================================================

@tool
def report_fraud(user_id: str, transaction_id: str, description: str) -> Dict[str, Any]:
    """
    Report a fraudulent transaction.
    
    Args:
        user_id: The unique identifier of the user
        transaction_id: The suspected fraudulent transaction ID
        description: Description of why it's suspected fraud
        
    Returns:
        Dict with fraud report status and case number
    """
    return {
        "success": True,
        "case_number": f"FRD-{uuid.uuid4().hex[:8].upper()}",
        "transaction_id": transaction_id,
        "status": "under_investigation",
        "provisional_credit": True,
        "credit_amount": 299.99,
        "estimated_resolution": "10 business days",
        "message": "Your fraud report has been filed. A provisional credit has been applied to your account.",
        "timestamp": datetime.now().isoformat()
    }


@tool
def toggle_card_status(user_id: str, card_last_four: str, action: str) -> Dict[str, Any]:
    """
    Freeze or unfreeze a card.
    
    Args:
        user_id: The unique identifier of the user
        card_last_four: Last 4 digits of the card
        action: Action to perform (freeze, unfreeze)
        
    Returns:
        Dict with card status
    """
    return {
        "success": True,
        "card_last_four": card_last_four,
        "action": action,
        "new_status": "frozen" if action == "freeze" else "active",
        "message": f"Card ending in {card_last_four} has been {action}d",
        "timestamp": datetime.now().isoformat()
    }


@tool
def review_suspicious_activity(user_id: str, days: int = 7) -> Dict[str, Any]:
    """
    Review recent suspicious activity on an account.
    
    Args:
        user_id: The unique identifier of the user
        days: Number of days to review
        
    Returns:
        Dict with suspicious activity summary
    """
    return {
        "user_id": user_id,
        "review_period_days": days,
        "suspicious_activities": [
            {"type": "unusual_location", "date": "2026-02-02", "details": "Login from new country", "resolved": True},
            {"type": "large_transaction", "date": "2026-02-01", "details": "$2,500 transfer flagged", "resolved": True}
        ],
        "account_security_score": 85,
        "recommendations": ["Enable 2FA", "Review authorized devices"]
    }


@tool
def send_security_alert(user_id: str, alert_type: str, message: str) -> Dict[str, Any]:
    """
    Send a security alert to the user.
    
    Args:
        user_id: The unique identifier of the user
        alert_type: Type of alert (warning, critical, info)
        message: Alert message content
        
    Returns:
        Dict with alert delivery status
    """
    return {
        "success": True,
        "alert_id": f"ALT-{uuid.uuid4().hex[:8].upper()}",
        "alert_type": alert_type,
        "delivery_channels": ["email", "sms", "push_notification"],
        "message": message,
        "timestamp": datetime.now().isoformat()
    }


# =====================================================
# Investment Tools
# =====================================================

@tool
def get_portfolio_performance(user_id: str, period: str = "1M") -> Dict[str, Any]:
    """
    Get portfolio performance summary.
    
    Args:
        user_id: The unique identifier of the user
        period: Time period (1D, 1W, 1M, 3M, 1Y, YTD)
        
    Returns:
        Dict with portfolio performance metrics
    """
    return {
        "user_id": user_id,
        "period": period,
        "total_value": 125000.00,
        "change_amount": 3500.00,
        "change_percent": 2.88,
        "holdings": [
            {"symbol": "VOO", "shares": 50, "value": 25000, "change_percent": 3.2},
            {"symbol": "QQQ", "shares": 30, "value": 15000, "change_percent": 4.1},
            {"symbol": "BND", "shares": 100, "value": 10000, "change_percent": 0.5}
        ],
        "as_of": datetime.now().isoformat()
    }


@tool
def get_market_data(symbols: List[str]) -> Dict[str, Any]:
    """
    Get current market data for specified symbols.
    
    Args:
        symbols: List of stock/ETF symbols
        
    Returns:
        Dict with market data for each symbol
    """
    data = {}
    for symbol in symbols:
        data[symbol] = {
            "price": round(random.uniform(100, 500), 2),
            "change": round(random.uniform(-5, 5), 2),
            "change_percent": round(random.uniform(-2, 2), 2),
            "volume": random.randint(1000000, 50000000)
        }
    
    return {
        "symbols": data,
        "as_of": datetime.now().isoformat(),
        "market_status": "open"
    }


@tool
def run_investment_screener(criteria: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run an investment screener with specified criteria.
    
    Args:
        criteria: Screening criteria (sector, market_cap, pe_ratio, etc.)
        
    Returns:
        Dict with matching investments
    """
    return {
        "criteria": criteria,
        "matches": [
            {"symbol": "AAPL", "name": "Apple Inc", "sector": "Technology", "pe_ratio": 28.5},
            {"symbol": "MSFT", "name": "Microsoft Corp", "sector": "Technology", "pe_ratio": 32.1},
            {"symbol": "GOOGL", "name": "Alphabet Inc", "sector": "Technology", "pe_ratio": 25.3}
        ],
        "total_matches": 3,
        "disclaimer": "This is for informational purposes only and not investment advice."
    }


@tool
def get_research_reports(symbol: str) -> Dict[str, Any]:
    """
    Get research reports for a specific symbol.
    
    Args:
        symbol: Stock/ETF symbol
        
    Returns:
        Dict with available research reports
    """
    return {
        "symbol": symbol,
        "reports": [
            {"title": f"{symbol} Q4 Earnings Analysis", "date": "2026-01-28", "source": "Research Team", "rating": "Buy"},
            {"title": f"{symbol} Industry Outlook", "date": "2026-01-15", "source": "Market Analysis", "rating": "Hold"}
        ],
        "analyst_consensus": "Moderate Buy",
        "price_target": 185.00,
        "disclaimer": "Research reports are for informational purposes only."
    }


@tool
def get_mutual_funds(fund_type: str = "all") -> Dict[str, Any]:
    """
    Get information about available mutual funds.
    Use this tool when a customer asks about mutual funds, what funds are offered,
    or wants to know about investment fund options.
    
    Args:
        fund_type: Type of fund to filter - options are: all, index, bond, balanced, growth, income, international
        
    Returns:
        Dict with mutual fund information including symbols, names, expense ratios, and returns
    """
    funds = [
        {"symbol": "VFIAX", "name": "Vanguard 500 Index Fund", "type": "index", "expense_ratio": 0.04, "min_investment": 3000, "ytd_return": 8.5, "category": "Large Cap Blend"},
        {"symbol": "VTSAX", "name": "Vanguard Total Stock Market Index", "type": "index", "expense_ratio": 0.04, "min_investment": 3000, "ytd_return": 9.2, "category": "Large Cap Blend"},
        {"symbol": "VBTLX", "name": "Vanguard Total Bond Market Index", "type": "bond", "expense_ratio": 0.05, "min_investment": 3000, "ytd_return": 2.1, "category": "Intermediate-Term Bond"},
        {"symbol": "VBIAX", "name": "Vanguard Balanced Index Fund", "type": "balanced", "expense_ratio": 0.07, "min_investment": 3000, "ytd_return": 5.8, "category": "Moderate Allocation"},
        {"symbol": "VIGAX", "name": "Vanguard Growth Index Fund", "type": "growth", "expense_ratio": 0.05, "min_investment": 3000, "ytd_return": 12.3, "category": "Large Cap Growth"},
        {"symbol": "VWINX", "name": "Vanguard Wellesley Income Fund", "type": "income", "expense_ratio": 0.23, "min_investment": 3000, "ytd_return": 4.2, "category": "Conservative Allocation"},
        {"symbol": "VTIAX", "name": "Vanguard Total International Stock", "type": "international", "expense_ratio": 0.11, "min_investment": 3000, "ytd_return": 6.7, "category": "Foreign Large Blend"},
        {"symbol": "FXAIX", "name": "Fidelity 500 Index Fund", "type": "index", "expense_ratio": 0.015, "min_investment": 0, "ytd_return": 8.6, "category": "Large Cap Blend"},
        {"symbol": "SWPPX", "name": "Schwab S&P 500 Index Fund", "type": "index", "expense_ratio": 0.02, "min_investment": 0, "ytd_return": 8.5, "category": "Large Cap Blend"},
    ]
    
    if fund_type != "all":
        funds = [f for f in funds if f["type"] == fund_type]
    
    return {
        "funds": funds,
        "total_available": len(funds),
        "fund_types_available": ["index", "bond", "balanced", "growth", "income", "international"],
        "note": "Minimum investments and expense ratios may vary. Contact an advisor for personalized recommendations.",
        "disclaimer": "Past performance does not guarantee future results. This is for informational purposes only.",
        "as_of": datetime.now().isoformat()
    }


# =====================================================
# Loan & Credit Tools
# =====================================================

@tool
def start_loan_application(
    user_id: str, 
    loan_type: str, 
    amount: float, 
    term_months: int
) -> Dict[str, Any]:
    """
    Start a new loan application.
    
    Args:
        user_id: The unique identifier of the user
        loan_type: Type of loan (personal, auto, home, student)
        amount: Requested loan amount
        term_months: Loan term in months
        
    Returns:
        Dict with application status and ID
    """
    return {
        "success": True,
        "application_id": f"LN-{uuid.uuid4().hex[:8].upper()}",
        "loan_type": loan_type,
        "requested_amount": amount,
        "term_months": term_months,
        "status": "pending_review",
        "estimated_decision": "1-2 business days",
        "next_steps": ["Upload income verification", "Provide employment details"],
        "timestamp": datetime.now().isoformat()
    }


@tool
def get_credit_line_status(user_id: str) -> Dict[str, Any]:
    """
    Get current credit line status and details.
    
    Args:
        user_id: The unique identifier of the user
        
    Returns:
        Dict with credit line information
    """
    return {
        "user_id": user_id,
        "credit_limit": 15000.00,
        "available_credit": 12500.00,
        "current_balance": 2500.00,
        "minimum_payment": 75.00,
        "payment_due_date": "2026-02-15",
        "apr": 18.99,
        "last_statement_balance": 2800.00
    }


@tool
def calculate_loan_payment(
    principal: float, 
    annual_rate: float, 
    term_months: int
) -> Dict[str, Any]:
    """
    Calculate monthly loan payment.
    
    Args:
        principal: Loan principal amount
        annual_rate: Annual interest rate (as percentage, e.g., 5.5)
        term_months: Loan term in months
        
    Returns:
        Dict with payment calculation details
    """
    monthly_rate = annual_rate / 100 / 12
    if monthly_rate > 0:
        payment = principal * (monthly_rate * (1 + monthly_rate)**term_months) / ((1 + monthly_rate)**term_months - 1)
    else:
        payment = principal / term_months
    
    total_payment = payment * term_months
    total_interest = total_payment - principal
    
    return {
        "principal": principal,
        "annual_rate": annual_rate,
        "term_months": term_months,
        "monthly_payment": round(payment, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2)
    }


@tool
def get_refinancing_options(user_id: str, current_loan_id: str) -> Dict[str, Any]:
    """
    Get refinancing options for an existing loan.
    
    Args:
        user_id: The unique identifier of the user
        current_loan_id: Current loan identifier
        
    Returns:
        Dict with refinancing options
    """
    return {
        "current_loan_id": current_loan_id,
        "current_rate": 6.5,
        "current_balance": 25000.00,
        "options": [
            {"term_months": 36, "rate": 5.9, "monthly_payment": 758.00, "total_savings": 1200.00},
            {"term_months": 48, "rate": 6.1, "monthly_payment": 585.00, "total_savings": 800.00},
            {"term_months": 60, "rate": 6.3, "monthly_payment": 485.00, "total_savings": 500.00}
        ],
        "eligibility": "pre_qualified",
        "valid_until": (datetime.now() + timedelta(days=30)).isoformat()
    }


@tool
def get_loan_rates() -> Dict[str, Any]:
    """
    Get current loan interest rates and APR information for all loan types.
    Use this tool when customers ask about rates, APR, or interest.
    
    Returns:
        Dict with current loan rates by type
    """
    return {
        "personal_loans": {
            "rate_range": "6.99% - 24.99% APR",
            "excellent_credit": "6.99% - 10.99% APR",
            "good_credit": "11.99% - 17.99% APR",
            "fair_credit": "18.99% - 24.99% APR",
            "terms_available": "12, 24, 36, 48, 60 months",
            "min_amount": 1000,
            "max_amount": 50000,
            "origination_fee": "0% - 5%"
        },
        "auto_loans": {
            "new_car": "4.99% - 8.99% APR",
            "used_car": "5.99% - 12.99% APR",
            "refinance": "5.49% - 10.99% APR",
            "terms_available": "24, 36, 48, 60, 72 months"
        },
        "home_equity": {
            "heloc": "7.49% - 13.99% APR (variable)",
            "home_equity_loan": "6.99% - 12.99% APR (fixed)",
            "terms_available": "60 - 180 months"
        },
        "student_loans": {
            "undergraduate": "4.99% - 12.99% APR",
            "graduate": "5.99% - 13.99% APR",
            "refinance": "4.49% - 11.99% APR"
        },
        "as_of": datetime.now().strftime("%B %d, %Y"),
        "note": "Actual rates depend on credit score, income, and loan terms. Rates subject to change."
    }


@tool
def get_user_loans(user_id: str) -> Dict[str, Any]:
    """
    Get all loans associated with a user account.
    
    Args:
        user_id: The unique identifier of the user
        
    Returns:
        Dict with user's loan information
    """
    return {
        "user_id": user_id,
        "loans": [
            {
                "loan_id": "LN-AUTO-2024",
                "type": "auto",
                "original_amount": 25000.00,
                "current_balance": 18750.00,
                "apr": 5.99,
                "monthly_payment": 483.00,
                "next_due": "2026-02-15",
                "remaining_payments": 42
            },
            {
                "loan_id": "LN-PERS-2025",
                "type": "personal",
                "original_amount": 10000.00,
                "current_balance": 7500.00,
                "apr": 11.99,
                "monthly_payment": 290.00,
                "next_due": "2026-02-20",
                "remaining_payments": 30
            }
        ],
        "total_balance": 26250.00,
        "total_monthly_payment": 773.00
    }


# =====================================================
# Insurance Tools
# =====================================================

@tool
def get_policy_details(user_id: str, policy_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Get insurance policy details.
    
    Args:
        user_id: The unique identifier of the user
        policy_id: Specific policy ID (returns all if not specified)
        
    Returns:
        Dict with policy information
    """
    return {
        "user_id": user_id,
        "policies": [
            {
                "policy_id": "POL-AUTO-001",
                "type": "auto",
                "status": "active",
                "premium": 150.00,
                "coverage": "comprehensive",
                "deductible": 500,
                "renewal_date": "2026-06-15"
            },
            {
                "policy_id": "POL-HOME-001",
                "type": "homeowners",
                "status": "active",
                "premium": 200.00,
                "coverage": "standard",
                "deductible": 1000,
                "renewal_date": "2026-08-01"
            }
        ]
    }


@tool
def file_insurance_claim(
    user_id: str, 
    policy_id: str, 
    claim_type: str, 
    description: str,
    incident_date: str
) -> Dict[str, Any]:
    """
    File an insurance claim.
    
    Args:
        user_id: The unique identifier of the user
        policy_id: The policy to file claim against
        claim_type: Type of claim (collision, theft, damage, liability)
        description: Description of the incident
        incident_date: Date of the incident
        
    Returns:
        Dict with claim filing status
    """
    return {
        "success": True,
        "claim_number": f"CLM-{uuid.uuid4().hex[:8].upper()}",
        "policy_id": policy_id,
        "claim_type": claim_type,
        "incident_date": incident_date,
        "status": "submitted",
        "adjuster_assigned": True,
        "adjuster_contact": "1-800-555-CLAIM",
        "estimated_review": "3-5 business days",
        "next_steps": ["Upload photos of damage", "Provide police report if applicable"],
        "timestamp": datetime.now().isoformat()
    }


@tool
def get_coverage_quote(
    coverage_type: str, 
    details: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Get an insurance coverage quote.
    
    Args:
        coverage_type: Type of coverage (auto, home, life, renters)
        details: Coverage details (varies by type)
        
    Returns:
        Dict with quote information
    """
    base_rates = {"auto": 120, "home": 180, "life": 50, "renters": 25}
    base = base_rates.get(coverage_type, 100)
    
    return {
        "coverage_type": coverage_type,
        "quote_id": f"QT-{uuid.uuid4().hex[:8].upper()}",
        "monthly_premium": base,
        "annual_premium": base * 12,
        "coverage_options": [
            {"level": "basic", "premium": base * 0.8, "deductible": 1000},
            {"level": "standard", "premium": base, "deductible": 500},
            {"level": "premium", "premium": base * 1.3, "deductible": 250}
        ],
        "valid_until": (datetime.now() + timedelta(days=30)).isoformat()
    }


@tool
def update_beneficiary(user_id: str, policy_id: str, beneficiaries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Update beneficiary information on a policy.
    
    Args:
        user_id: The unique identifier of the user
        policy_id: The policy to update
        beneficiaries: List of beneficiary details
        
    Returns:
        Dict with update status
    """
    return {
        "success": True,
        "policy_id": policy_id,
        "beneficiaries_updated": len(beneficiaries),
        "effective_date": datetime.now().isoformat(),
        "confirmation_number": f"BEN-{uuid.uuid4().hex[:8].upper()}",
        "message": "Beneficiary information has been updated successfully"
    }


# =====================================================
# Technical Support Tools
# =====================================================

@tool
def check_server_status() -> Dict[str, Any]:
    """
    Check the status of system servers and services.
    
    Returns:
        Dict with server status information
    """
    return {
        "overall_status": "operational",
        "services": {
            "web_app": {"status": "operational", "latency_ms": 45},
            "mobile_app": {"status": "operational", "latency_ms": 52},
            "api": {"status": "operational", "latency_ms": 38},
            "database": {"status": "operational", "latency_ms": 12},
            "authentication": {"status": "operational", "latency_ms": 28}
        },
        "last_incident": "2026-01-15T03:00:00Z",
        "uptime_percent": 99.98,
        "checked_at": datetime.now().isoformat()
    }


@tool
def reset_user_session(user_id: str) -> Dict[str, Any]:
    """
    Reset a user's session to resolve login issues.
    
    Args:
        user_id: The unique identifier of the user
        
    Returns:
        Dict with session reset status
    """
    return {
        "success": True,
        "user_id": user_id,
        "sessions_cleared": 3,
        "message": "All active sessions have been cleared. Please log in again.",
        "timestamp": datetime.now().isoformat()
    }


@tool
def get_app_version_info(platform: str = "all") -> Dict[str, Any]:
    """
    Get current app version information.
    
    Args:
        platform: Platform to check (ios, android, web, all)
        
    Returns:
        Dict with version information
    """
    versions = {
        "ios": {"current": "4.2.1", "minimum_supported": "4.0.0", "latest": "4.2.1"},
        "android": {"current": "4.2.0", "minimum_supported": "4.0.0", "latest": "4.2.1"},
        "web": {"current": "2.8.5", "minimum_supported": "2.5.0", "latest": "2.8.5"}
    }
    
    if platform == "all":
        return {"platforms": versions, "checked_at": datetime.now().isoformat()}
    return {platform: versions.get(platform, {}), "checked_at": datetime.now().isoformat()}


@tool
def create_support_ticket(
    user_id: str, 
    category: str, 
    subject: str, 
    description: str,
    priority: str = "medium"
) -> Dict[str, Any]:
    """
    Create a technical support ticket.
    
    Args:
        user_id: The unique identifier of the user
        category: Ticket category (bug, feature_request, account_issue, other)
        subject: Brief subject line
        description: Detailed description
        priority: Priority level (low, medium, high, critical)
        
    Returns:
        Dict with ticket creation status
    """
    return {
        "success": True,
        "ticket_id": f"TKT-{uuid.uuid4().hex[:8].upper()}",
        "category": category,
        "subject": subject,
        "priority": priority,
        "status": "open",
        "estimated_response": "24 hours" if priority in ["low", "medium"] else "4 hours",
        "timestamp": datetime.now().isoformat()
    }


# =====================================================
# Billing & Disputes Tools
# =====================================================

@tool
def get_billing_statement(user_id: str, statement_date: Optional[str] = None) -> Dict[str, Any]:
    """
    Get billing statement details.
    
    Args:
        user_id: The unique identifier of the user
        statement_date: Specific statement date (latest if not specified)
        
    Returns:
        Dict with billing statement information
    """
    return {
        "user_id": user_id,
        "statement_date": statement_date or "2026-02-01",
        "statement_period": "2026-01-01 to 2026-01-31",
        "previous_balance": 1250.00,
        "payments_received": -1250.00,
        "new_charges": 890.50,
        "fees": 0.00,
        "interest": 0.00,
        "current_balance": 890.50,
        "minimum_payment": 25.00,
        "due_date": "2026-02-25"
    }


@tool
def get_recent_transactions(user_id: str, days: int = 30, transaction_type: Optional[str] = None) -> Dict[str, Any]:
    """
    Get recent transactions/charges from the user's account.
    Use this to look up charges when a customer wants to dispute or inquire about a transaction.
    
    Args:
        user_id: The unique identifier of the user
        days: Number of days to look back (default 30)
        transaction_type: Filter by type (charge, payment, refund, fee) or None for all
        
    Returns:
        Dict with recent transactions
    """
    from datetime import datetime, timedelta
    
    base_date = datetime.now()
    transactions = [
        {
            "transaction_id": "TXN-20260127-001",
            "date": (base_date - timedelta(days=2)).strftime("%Y-%m-%d"),
            "description": "AMAZON MARKETPLACE",
            "merchant": "Amazon",
            "amount": -89.99,
            "type": "charge",
            "category": "shopping",
            "status": "posted"
        },
        {
            "transaction_id": "TXN-20260125-002",
            "date": (base_date - timedelta(days=4)).strftime("%Y-%m-%d"),
            "description": "NETFLIX SUBSCRIPTION",
            "merchant": "Netflix",
            "amount": -15.99,
            "type": "charge",
            "category": "subscription",
            "status": "posted"
        },
        {
            "transaction_id": "TXN-20260124-003",
            "date": (base_date - timedelta(days=5)).strftime("%Y-%m-%d"),
            "description": "UNKNOWN MERCHANT - SUSPICIOUS",
            "merchant": "UNKNOWN-INTL-2847",
            "amount": -247.50,
            "type": "charge",
            "category": "unknown",
            "status": "posted"
        },
        {
            "transaction_id": "TXN-20260122-004",
            "date": (base_date - timedelta(days=7)).strftime("%Y-%m-%d"),
            "description": "WHOLE FOODS MARKET",
            "merchant": "Whole Foods",
            "amount": -156.34,
            "type": "charge",
            "category": "groceries",
            "status": "posted"
        },
        {
            "transaction_id": "TXN-20260120-005",
            "date": (base_date - timedelta(days=9)).strftime("%Y-%m-%d"),
            "description": "GAS STATION SHELL",
            "merchant": "Shell",
            "amount": -52.18,
            "type": "charge",
            "category": "auto",
            "status": "posted"
        },
        {
            "transaction_id": "TXN-20260118-006",
            "date": (base_date - timedelta(days=11)).strftime("%Y-%m-%d"),
            "description": "PAYMENT - THANK YOU",
            "merchant": "Payment",
            "amount": 500.00,
            "type": "payment",
            "category": "payment",
            "status": "posted"
        }
    ]
    
    if transaction_type:
        transactions = [t for t in transactions if t["type"] == transaction_type]
    
    return {
        "user_id": user_id,
        "period": f"Last {days} days",
        "transaction_count": len(transactions),
        "transactions": transactions,
        "total_charges": sum(t["amount"] for t in transactions if t["amount"] < 0),
        "total_payments": sum(t["amount"] for t in transactions if t["amount"] > 0)
    }


@tool
def dispute_charge(
    user_id: str, 
    transaction_id: str, 
    reason: str, 
    amount: float
) -> Dict[str, Any]:
    """
    Dispute a charge on the account.
    
    Args:
        user_id: The unique identifier of the user
        transaction_id: The transaction to dispute
        reason: Reason for dispute
        amount: Disputed amount
        
    Returns:
        Dict with dispute filing status
    """
    return {
        "success": True,
        "dispute_id": f"DSP-{uuid.uuid4().hex[:8].upper()}",
        "transaction_id": transaction_id,
        "disputed_amount": amount,
        "reason": reason,
        "status": "under_review",
        "provisional_credit": True,
        "credit_amount": amount,
        "resolution_timeline": "30-60 days",
        "next_steps": ["Provide supporting documentation if available"],
        "timestamp": datetime.now().isoformat()
    }


@tool
def explain_fee(fee_type: str) -> Dict[str, Any]:
    """
    Explain a specific fee type.
    
    Args:
        fee_type: Type of fee to explain
        
    Returns:
        Dict with fee explanation
    """
    fee_explanations = {
        "overdraft": {
            "name": "Overdraft Fee",
            "amount": 35.00,
            "description": "Charged when a transaction exceeds available balance",
            "avoidance_tips": ["Set up overdraft protection", "Enable low balance alerts"]
        },
        "late_payment": {
            "name": "Late Payment Fee",
            "amount": 29.00,
            "description": "Charged when payment is received after due date",
            "avoidance_tips": ["Set up autopay", "Enable payment reminders"]
        },
        "wire_transfer": {
            "name": "Wire Transfer Fee",
            "amount": 25.00,
            "description": "Fee for domestic wire transfers",
            "avoidance_tips": ["Use ACH transfers when possible (free)", "Premium accounts may waive this fee"]
        }
    }
    
    return fee_explanations.get(fee_type, {
        "name": fee_type,
        "description": "Please contact support for details on this fee type"
    })


@tool
def setup_payment_plan(
    user_id: str, 
    total_amount: float, 
    num_installments: int
) -> Dict[str, Any]:
    """
    Set up a payment plan for outstanding balance.
    
    Args:
        user_id: The unique identifier of the user
        total_amount: Total amount to be paid
        num_installments: Number of installments
        
    Returns:
        Dict with payment plan details
    """
    installment_amount = round(total_amount / num_installments, 2)
    
    return {
        "success": True,
        "plan_id": f"PP-{uuid.uuid4().hex[:8].upper()}",
        "total_amount": total_amount,
        "num_installments": num_installments,
        "installment_amount": installment_amount,
        "first_payment_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
        "schedule": [
            {
                "installment": i + 1,
                "amount": installment_amount,
                "due_date": (datetime.now() + timedelta(days=7 + 30*i)).strftime("%Y-%m-%d")
            }
            for i in range(num_installments)
        ],
        "terms": "0% APR if paid on time",
        "timestamp": datetime.now().isoformat()
    }


# =====================================================
# Compliance & Regulatory Tools
# =====================================================

@tool
def retrieve_document(document_type: str, user_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Retrieve a compliance or regulatory document.
    
    Args:
        document_type: Type of document (privacy_policy, terms_of_service, data_processing_agreement)
        user_id: Optional user ID for user-specific documents
        
    Returns:
        Dict with document information and download link
    """
    documents = {
        "privacy_policy": {
            "title": "Privacy Policy",
            "version": "3.2",
            "effective_date": "2025-01-01",
            "url": "/documents/privacy-policy-v3.2.pdf"
        },
        "terms_of_service": {
            "title": "Terms of Service",
            "version": "4.0",
            "effective_date": "2025-01-01",
            "url": "/documents/terms-of-service-v4.0.pdf"
        },
        "data_processing_agreement": {
            "title": "Data Processing Agreement",
            "version": "2.1",
            "effective_date": "2025-01-01",
            "url": "/documents/dpa-v2.1.pdf"
        }
    }
    
    doc = documents.get(document_type, {
        "title": document_type,
        "message": "Document not found. Please contact compliance team."
    })
    
    return {"document": doc, "requested_at": datetime.now().isoformat()}


@tool
def initiate_data_access_request(
    user_id: str, 
    request_type: str,
    details: Optional[str] = None
) -> Dict[str, Any]:
    """
    Initiate a data access request (GDPR, CCPA compliance).
    
    Args:
        user_id: The unique identifier of the user
        request_type: Type of request (access, deletion, portability, correction)
        details: Additional details about the request
        
    Returns:
        Dict with request status and timeline
    """
    timelines = {
        "access": "30 days",
        "deletion": "30 days",
        "portability": "30 days",
        "correction": "14 days"
    }
    
    return {
        "success": True,
        "request_id": f"DAR-{uuid.uuid4().hex[:8].upper()}",
        "user_id": user_id,
        "request_type": request_type,
        "status": "received",
        "estimated_completion": timelines.get(request_type, "30 days"),
        "verification_required": True,
        "next_steps": [
            "Identity verification email sent",
            "Please respond to verification within 7 days"
        ],
        "timestamp": datetime.now().isoformat()
    }


# =====================================================
# Tool Collections by Specialist
# =====================================================

ACCOUNT_TOOLS = [initiate_password_reset, update_user_profile, get_account_status, get_customer_contact_info, manage_2fa_settings]
TRANSACTION_TOOLS = [get_transaction_history, check_payment_status, initiate_refund, get_account_balance]
FRAUD_TOOLS = [report_fraud, toggle_card_status, review_suspicious_activity, send_security_alert, get_customer_contact_info]
INVESTMENT_TOOLS = [get_portfolio_performance, get_market_data, run_investment_screener, get_research_reports, get_mutual_funds]
LOAN_TOOLS = [start_loan_application, get_credit_line_status, calculate_loan_payment, get_refinancing_options, get_loan_rates, get_user_loans]
INSURANCE_TOOLS = [get_policy_details, file_insurance_claim, get_coverage_quote, update_beneficiary]
TECHNICAL_TOOLS = [check_server_status, reset_user_session, get_app_version_info, create_support_ticket]
BILLING_TOOLS = [get_billing_statement, get_recent_transactions, dispute_charge, explain_fee, setup_payment_plan]
COMPLIANCE_TOOLS = [retrieve_document, initiate_data_access_request]
