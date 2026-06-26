import { createSlice, PayloadAction } from '@reduxjs/toolkit'

export interface AgentInfo {
  type: string
  name: string
  role: string
  color: string
  avatar: string
}

export interface AgentsState {
  agents: Record<string, AgentInfo>
  currentAgent: AgentInfo | null
}

const initialAgents: Record<string, AgentInfo> = {
  router: { type: 'router', name: 'Router Agent', role: 'The Dispatcher', color: '#8B5CF6', avatar: '🎯' },
  account: { type: 'account', name: 'Account Management Specialist', role: 'The Administrator', color: '#3B82F6', avatar: '👤' },
  transaction: { type: 'transaction', name: 'Transaction Specialist', role: 'The Banker', color: '#10B981', avatar: '💰' },
  fraud: { type: 'fraud', name: 'Fraud Prevention Specialist', role: 'The Security Officer', color: '#EF4444', avatar: '🛡️' },
  investment: { type: 'investment', name: 'Investment Advisor Specialist', role: 'The Financial Planner', color: '#F59E0B', avatar: '📈' },
  loan: { type: 'loan', name: 'Loan & Credit Specialist', role: 'The Loan Officer', color: '#14B8A6', avatar: '🏦' },
  insurance: { type: 'insurance', name: 'Insurance Specialist', role: 'The Insurer', color: '#6366F1', avatar: '🔒' },
  technical: { type: 'technical', name: 'Technical Support Specialist', role: 'The IT Helper', color: '#06B6D4', avatar: '💻' },
  billing: { type: 'billing', name: 'Billing & Disputes Specialist', role: 'The Accountant', color: '#F97316', avatar: '📋' },
  compliance: { type: 'compliance', name: 'Compliance & Regulatory Specialist', role: 'The Regulator', color: '#7C3AED', avatar: '⚖️' },
  supervisor: { type: 'supervisor', name: 'Supervisor Agent', role: 'The Quality Manager', color: '#1E40AF', avatar: '👔' },
  sentiment: { type: 'sentiment', name: 'Sentiment Analysis Agent', role: 'The Empath', color: '#EC4899', avatar: '💭' },
}

const initialState: AgentsState = {
  agents: initialAgents,
  currentAgent: null,
}

const agentsSlice = createSlice({
  name: 'agents',
  initialState,
  reducers: {
    setCurrentAgent: (state, action: PayloadAction<AgentInfo | null>) => {
      state.currentAgent = action.payload
    },
    setAgents: (state, action: PayloadAction<Record<string, AgentInfo>>) => {
      state.agents = action.payload
    },
  },
})

export const { setCurrentAgent, setAgents } = agentsSlice.actions
export default agentsSlice.reducer
