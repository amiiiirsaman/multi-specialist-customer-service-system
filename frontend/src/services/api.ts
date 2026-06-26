import axios from 'axios'
import type { SessionStartRequest, SessionStartResponse, SessionEndResponse, MessageResponse } from '../types'

// Use relative URL so Vite proxy handles CORS in development
const API_BASE_URL = import.meta.env.VITE_API_URL || ''
const API_PREFIX = '/api/v1'

const api = axios.create({
  baseURL: `${API_BASE_URL}${API_PREFIX}`,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const sessionApi = {
  start: async (request: SessionStartRequest): Promise<SessionStartResponse> => {
    const response = await api.post<SessionStartResponse>('/sessions/start', request)
    return response.data
  },

  end: async (sessionId: string): Promise<SessionEndResponse> => {
    const response = await api.post<SessionEndResponse>(`/sessions/${sessionId}/end`)
    return response.data
  },

  sendMessage: async (sessionId: string, text: string): Promise<MessageResponse> => {
    const response = await api.post<MessageResponse>(`/sessions/${sessionId}/message`, { text })
    return response.data
  },
}

export const historyApi = {
  get: async (userId: string, limit: number = 10) => {
    const response = await api.get(`/history/${userId}`, { params: { limit } })
    return response.data
  },
}

export const agentsApi = {
  list: async () => {
    const response = await api.get('/agents')
    return response.data
  },
}

export const metricsApi = {
  get: async () => {
    const response = await api.get('/metrics')
    return response.data
  },
}

export const healthApi = {
  check: async () => {
    const response = await axios.get(`${API_BASE_URL}/health`)
    return response.data
  },
}

export default api
