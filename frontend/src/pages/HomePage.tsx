import { useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { useDispatch } from 'react-redux'
import { motion } from 'framer-motion'
import { MessageSquare, Bot, Shield, TrendingUp, CreditCard, Users } from 'lucide-react'
import { sessionApi } from '../services/api'
import { sessionStarted, startSession } from '../store/slices/sessionSlice'

const agents = [
  { icon: Bot, name: 'Router Agent', color: 'bg-purple-500', description: 'Routes your query to the right specialist' },
  { icon: Users, name: 'Account Specialist', color: 'bg-blue-500', description: 'Account management & security' },
  { icon: CreditCard, name: 'Transaction Specialist', color: 'bg-emerald-500', description: 'Payments & transactions' },
  { icon: Shield, name: 'Fraud Prevention', color: 'bg-red-500', description: 'Security & fraud detection' },
  { icon: TrendingUp, name: 'Investment Advisor', color: 'bg-amber-500', description: 'Portfolio & market info' },
]

export default function HomePage() {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const [userName, setUserName] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleStartChat = async () => {
    if (!userName.trim()) {
      alert('Please enter your name')
      return
    }

    setIsLoading(true)
    try {
      const userId = `user_${Date.now()}`
      dispatch(startSession({ userId, userName }))
      
      const response = await sessionApi.start({
        user_id: userId,
        user_name: userName,
        channel: 'web',
      })
      
      dispatch(sessionStarted({
        sessionId: response.session_id,
        token: response.token,
      }))
      
      navigate(`/chat/${response.session_id}`)
    } catch (error) {
      console.error('Failed to start session:', error)
      alert('Failed to start chat session. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="py-6 px-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
              <MessageSquare className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-semibold text-gray-800">Customer Service AI</span>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="max-w-6xl mx-auto px-4 py-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-16"
        >
          <h1 className="text-5xl font-heading font-bold text-gray-900 mb-6">
            Multi-Specialist AI Support
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto mb-8">
            Get instant help from our team of 12 specialized AI agents. 
            From account management to fraud prevention, we've got you covered.
          </p>

          {/* Start Chat Form */}
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-8">
            <input
              type="text"
              placeholder="Enter your name"
              value={userName}
              onChange={(e) => setUserName(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleStartChat()}
              className="px-6 py-4 border border-gray-200 rounded-full text-lg w-full sm:w-80 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleStartChat}
              disabled={isLoading}
              className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-full text-lg font-medium hover:shadow-lg transition-shadow disabled:opacity-50"
            >
              {isLoading ? 'Starting...' : 'Start Chat'}
            </motion.button>
          </div>
        </motion.div>

        {/* Agent Cards */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4"
        >
          {agents.map((agent, index) => (
            <motion.div
              key={agent.name}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 * index }}
              className="bg-white rounded-2xl p-6 shadow-sm hover:shadow-md transition-shadow"
            >
              <div className={`w-12 h-12 ${agent.color} rounded-xl flex items-center justify-center mb-4`}>
                <agent.icon className="w-6 h-6 text-white" />
              </div>
              <h3 className="font-semibold text-gray-800 mb-2">{agent.name}</h3>
              <p className="text-sm text-gray-500">{agent.description}</p>
            </motion.div>
          ))}
        </motion.div>

        {/* Features */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.6 }}
          className="mt-20 grid grid-cols-1 md:grid-cols-3 gap-8"
        >
          <div className="text-center">
            <div className="text-4xl mb-4">⚡</div>
            <h3 className="text-xl font-semibold mb-2">Instant Routing</h3>
            <p className="text-gray-600">
              Our Router Agent analyzes your query and connects you with the right specialist in milliseconds.
            </p>
          </div>
          <div className="text-center">
            <div className="text-4xl mb-4">💭</div>
            <h3 className="text-xl font-semibold mb-2">Sentiment Aware</h3>
            <p className="text-gray-600">
              Real-time emotion detection ensures our agents respond with appropriate empathy.
            </p>
          </div>
          <div className="text-center">
            <div className="text-4xl mb-4">✅</div>
            <h3 className="text-xl font-semibold mb-2">Quality Assured</h3>
            <p className="text-gray-600">
              Every response is reviewed by our Supervisor Agent before reaching you.
            </p>
          </div>
        </motion.div>
      </main>
    </div>
  )
}
