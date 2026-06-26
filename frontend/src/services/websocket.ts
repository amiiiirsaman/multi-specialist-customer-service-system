import { io, Socket } from 'socket.io-client'
import type { WSEvent } from '../types'

// WebSocket URL - connect directly to backend for WebSocket connections
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8001'

export type WebSocketEventHandler = (event: WSEvent) => void

class WebSocketService {
  private socket: WebSocket | null = null
  private sessionId: string | null = null
  private token: string | null = null
  private eventHandlers: Set<WebSocketEventHandler> = new Set()
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private heartbeatInterval: ReturnType<typeof setInterval> | null = null

  connect(sessionId: string, token: string): Promise<void> {
    return new Promise((resolve, reject) => {
      this.sessionId = sessionId
      this.token = token
      
      // Build WebSocket URL - connect directly to backend
      const wsUrl = `${WS_URL}/ws/${sessionId}?token=${token}`
      console.log('Connecting to WebSocket:', wsUrl)
      
      try {
        this.socket = new WebSocket(wsUrl)
        
        this.socket.onopen = () => {
          console.log('WebSocket connected')
          this.reconnectAttempts = 0
          this.startHeartbeat()
          resolve()
        }
        
        this.socket.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data) as WSEvent
            this.notifyHandlers(data)
          } catch (error) {
            console.error('Failed to parse WebSocket message:', error)
          }
        }
        
        this.socket.onclose = (event) => {
          console.log('WebSocket closed:', event.code, event.reason)
          this.stopHeartbeat()
          this.attemptReconnect()
        }
        
        this.socket.onerror = (error) => {
          console.error('WebSocket error:', error)
          reject(error)
        }
      } catch (error) {
        reject(error)
      }
    })
  }

  disconnect(): void {
    this.stopHeartbeat()
    if (this.socket) {
      this.socket.close()
      this.socket = null
    }
    this.sessionId = null
    this.token = null
  }

  sendMessage(text: string): void {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({
        event: 'user_message',
        text,
      }))
    } else {
      console.error('WebSocket is not connected')
    }
  }

  sendTyping(isTyping: boolean): void {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({
        event: 'user_typing',
        is_typing: isTyping,
      }))
    }
  }

  addEventHandler(handler: WebSocketEventHandler): void {
    this.eventHandlers.add(handler)
  }

  removeEventHandler(handler: WebSocketEventHandler): void {
    this.eventHandlers.delete(handler)
  }

  private notifyHandlers(event: WSEvent): void {
    this.eventHandlers.forEach(handler => handler(event))
  }

  private startHeartbeat(): void {
    this.heartbeatInterval = setInterval(() => {
      if (this.socket && this.socket.readyState === WebSocket.OPEN) {
        this.socket.send(JSON.stringify({ event: 'heartbeat' }))
      }
    }, 30000) // 30 seconds
  }

  private stopHeartbeat(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval)
      this.heartbeatInterval = null
    }
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts && this.sessionId && this.token) {
      this.reconnectAttempts++
      console.log(`Attempting reconnect ${this.reconnectAttempts}/${this.maxReconnectAttempts}`)
      
      setTimeout(() => {
        this.connect(this.sessionId!, this.token!)
          .catch(error => console.error('Reconnect failed:', error))
      }, this.reconnectDelay * this.reconnectAttempts)
    }
  }

  isConnected(): boolean {
    return this.socket !== null && this.socket.readyState === WebSocket.OPEN
  }
}

export const websocketService = new WebSocketService()
export default websocketService
