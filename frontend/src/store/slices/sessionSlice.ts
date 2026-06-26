import { createSlice, PayloadAction } from '@reduxjs/toolkit'

export interface SessionState {
  sessionId: string | null
  token: string | null
  userId: string | null
  userName: string | null
  isConnected: boolean
  isLoading: boolean
  error: string | null
}

const initialState: SessionState = {
  sessionId: null,
  token: null,
  userId: null,
  userName: null,
  isConnected: false,
  isLoading: false,
  error: null,
}

const sessionSlice = createSlice({
  name: 'session',
  initialState,
  reducers: {
    startSession: (state, action: PayloadAction<{ userId: string; userName: string }>) => {
      state.isLoading = true
      state.error = null
      state.userId = action.payload.userId
      state.userName = action.payload.userName
    },
    sessionStarted: (state, action: PayloadAction<{ sessionId: string; token: string }>) => {
      state.sessionId = action.payload.sessionId
      state.token = action.payload.token
      state.isLoading = false
    },
    setConnected: (state, action: PayloadAction<boolean>) => {
      state.isConnected = action.payload
    },
    sessionError: (state, action: PayloadAction<string>) => {
      state.error = action.payload
      state.isLoading = false
    },
    endSession: (state) => {
      return initialState
    },
  },
})

export const { startSession, sessionStarted, setConnected, sessionError, endSession } = sessionSlice.actions
export default sessionSlice.reducer
