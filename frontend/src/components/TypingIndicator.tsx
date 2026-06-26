import { motion } from 'framer-motion'

interface TypingIndicatorProps {
  agentName: string | null
}

export default function TypingIndicator({ agentName }: TypingIndicatorProps) {
  return (
    <div className="flex items-center gap-3">
      <div className="w-10 h-10 bg-gray-200 rounded-full flex items-center justify-center">
        <span className="text-xl">🤖</span>
      </div>
      
      <div className="bg-gray-100 rounded-2xl px-4 py-3">
        <div className="flex items-center gap-2">
          {agentName && (
            <span className="text-xs text-gray-500 mr-2">
              {agentName} is typing
            </span>
          )}
          <div className="flex items-center gap-1">
            {[0, 1, 2].map((i) => (
              <motion.div
                key={i}
                className="w-2 h-2 bg-gray-400 rounded-full"
                animate={{
                  y: [0, -5, 0],
                }}
                transition={{
                  duration: 0.6,
                  repeat: Infinity,
                  delay: i * 0.15,
                }}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
