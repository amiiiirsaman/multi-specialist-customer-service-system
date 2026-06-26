import { motion } from 'framer-motion'
import { ArrowRight } from 'lucide-react'

interface Handoff {
  id: string
  fromAgent: string
  toAgent: string
  reason: string
  timestamp: string
}

interface HandoffIndicatorProps {
  handoff: Handoff
}

export default function HandoffIndicator({ handoff }: HandoffIndicatorProps) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex justify-center my-4"
    >
      <div className="bg-gradient-to-r from-purple-50 to-blue-50 border border-purple-100 rounded-full px-4 py-2 flex items-center gap-2 shadow-sm">
        <span className="text-sm font-medium text-purple-700">
          {handoff.fromAgent}
        </span>
        <ArrowRight className="w-4 h-4 text-purple-400" />
        <span className="text-sm font-medium text-blue-700">
          {handoff.toAgent}
        </span>
      </div>
    </motion.div>
  )
}
