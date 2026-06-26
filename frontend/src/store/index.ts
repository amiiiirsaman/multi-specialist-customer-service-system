import { configureStore } from '@reduxjs/toolkit'
import sessionReducer from './slices/sessionSlice'
import messagesReducer from './slices/messagesSlice'
import agentsReducer from './slices/agentsSlice'

export const store = configureStore({
  reducer: {
    session: sessionReducer,
    messages: messagesReducer,
    agents: agentsReducer,
  },
})

export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch
