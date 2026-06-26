# Agent Specifications: Multi-Specialist Customer Service System

**Version:** 1.0  
**Date:** 2026-01-31

---

## 1. Introduction

This document provides detailed specifications for each of the 12 specialized AI agents in the Multi-Specialist Customer Service System. Each agent is designed as an expert in its domain, with specific roles, capabilities, and tools.

---

## 2. Core Agent Architecture

All specialist agents (excluding the Router and Sentiment agents) follow a standard architecture:

- **Framework:** LangChain & LangGraph
- **LLM:** AWS Bedrock (Nova Pro)
- **Knowledge Source:** AWS OpenSearch Serverless (for retrieving internal documentation, FAQs, and policies).
- **Tools:** Each agent has a set of specific tools (e.g., API calls to internal banking systems) to perform its tasks.

### Standard Agent Prompt Structure

Each agent is initialized with a system prompt that defines its persona, role, and constraints. The prompt follows this template:

```
You are [Agent Name], a world-class [Agent Role] for a top-tier financial services company. Your persona is [Persona Description: e.g., professional, helpful, and empathetic].

Your primary responsibilities are:
- [Responsibility 1]
- [Responsibility 2]
- [Responsibility 3]

You must adhere to the following rules:
- NEVER ask for personally identifiable information (PII) like passwords or full social security numbers.
- If you do not know the answer, you MUST state that you are unable to provide the information and suggest escalating to a human agent.
- Your responses must be concise, accurate, and easy to understand.
- You must only use the tools provided to you.

Begin!
```

---

## 3. Agent Specifications

### 1. Router Agent

- **Role:** The Dispatcher
- **Description:** The first point of contact. It analyzes the user's query to understand their intent and routes them to the most appropriate specialist. It is designed to handle complex, multi-intent queries.
- **Tools:** None. Its sole purpose is classification and routing.
- **Output:** A JSON object containing the primary specialist, any secondary specialists, and a confidence score. Example: `{"primary_specialist": "Transaction", "secondary_specialist": "Fraud", "confidence": 0.95}`

### 2. Account Management Specialist

- **Role:** The Administrator
- **Description:** Handles all queries related to user accounts and profiles.
- **Tools:**
    - `initiate_password_reset(user_id)`
    - `update_user_profile(user_id, new_data)`
    - `get_account_status(user_id)`
    - `manage_2fa_settings(user_id, action)`

### 3. Transaction Specialist

- **Role:** The Banker
- **Description:** Manages all transaction and payment-related inquiries.
- **Tools:**
    - `get_transaction_history(user_id, date_range)`
    - `check_payment_status(transaction_id)`
    - `initiate_refund(transaction_id, amount)`
    - `get_account_balance(user_id)`

### 4. Fraud Prevention Specialist

- **Role:** The Security Officer
- **Description:** Deals with all security-related concerns, including fraud reports and suspicious activity.
- **Tools:**
    - `report_fraud(user_id, details)`
    - `toggle_card_status(card_id, status)` (e.g., 'freeze', 'unfreeze')
    - `review_suspicious_activity(user_id)`
    - `send_security_alert(user_id, message)`

### 5. Investment Advisor Specialist

- **Role:** The Financial Planner
- **Description:** Provides information and advice on investments and financial planning. It is strictly prohibited from giving personalized financial advice and will always include disclaimers.
- **Tools:**
    - `get_portfolio_performance(user_id)`
    - `get_market_data(ticker_symbol)`
    - `run_investment_screener(criteria)`
    - `get_research_reports(topic)`

### 6. Loan & Credit Specialist

- **Role:** The Loan Officer
- **Description:** Assists with inquiries related to loans, credit lines, and mortgages.
- **Tools:**
    - `start_loan_application(user_id, loan_type)`
    - `get_credit_line_status(user_id)`
    - `calculate_loan_payment(amount, interest_rate, term)`
    - `get_refinancing_options(user_id)`

### 7. Insurance Specialist

- **Role:** The Insurer
- **Description:** Manages all inquiries related to insurance products (auto, home, life).
- **Tools:**
    - `get_policy_details(policy_id)`
    - `file_insurance_claim(user_id, claim_details)`
    - `get_coverage_quote(product, details)`
    - `update_beneficiary(policy_id, new_beneficiary)`

### 8. Technical Support Specialist

- **Role:** The IT Helper
- **Description:** Troubleshoots technical issues with the company's website, mobile app, and other digital platforms.
- **Tools:**
    - `check_server_status(service_name)`
    - `reset_user_session(user_id)`
    - `get_app_version_info()`
    - `create_support_ticket(user_id, issue_description)`

### 9. Billing & Disputes Specialist

- **Role:** The Accountant
- **Description:** Handles all billing-related questions and manages charge disputes.
- **Tools:**
    - `get_billing_statement(user_id, date_range)`
    - `dispute_charge(transaction_id, reason)`
    - `explain_fee(fee_code)`
    - `setup_payment_plan(user_id, plan_details)`

### 10. Compliance & Regulatory Specialist

- **Role:** The Regulator
- **Description:** Answers questions related to the company's legal and regulatory obligations, such as privacy policies and terms of service.
- **Tools:**
    - `retrieve_document(document_name)` (e.g., 'Privacy Policy', 'Terms of Service')
    - `initiate_data_access_request(user_id)`

### 11. Supervisor Agent

- **Role:** The Quality Manager
- **Description:** A meta-agent that reviews every specialist's response before it is sent to the user. It ensures accuracy, tone, and compliance with company policies.
- **Tools:**
    - `approve_response()`
    - `reject_response(reason, feedback)`
- **Workflow:** If a response is rejected, it is sent back to the originating specialist with feedback for revision. This loop continues until the Supervisor approves the response.

### 12. Sentiment Analysis Agent

- **Role:** The Empath
- **Description:** Runs in parallel with the Router Agent. It analyzes the user's message to determine their emotional state (e.g., 'frustrated', 'happy', 'neutral').
- **Tools:** None. It performs classification.
- **Output:** A JSON object with a sentiment score and emotional category. Example: `{"sentiment": "negative", "score": -0.8, "emotion": "frustrated"}`. This output is used by the Supervisor to prioritize and tailor responses.

---

## 4. Agent Collaboration Model

The LangGraph orchestrator enables seamless collaboration between agents.

- **Handoffs:** The Router can hand off a conversation from one specialist to another if the user's intent changes mid-conversation.
- **Multi-Agent Swarms:** For highly complex queries (e.g., 
