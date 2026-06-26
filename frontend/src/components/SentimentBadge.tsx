import { motion } from 'framer-motion'
import { Smile, Meh, Frown, AlertTriangle } from 'lucide-react'

interface SentimentData {
  sentiment: 'positive' | 'neutral' | 'negative'
  score: number
  emotion: string
  urgency: string
}

interface SentimentBadgeProps {
  sentiment: SentimentData
}

const sentimentConfig = {
  positive: {
    icon: Smile,
    bgColor: 'bg-green-50',
    textColor: 'text-green-600',
    borderColor: 'border-green-200',
    iconColor: 'text-green-500',
  },
  neutral: {
    icon: Meh,
    bgColor: 'bg-gray-50',
    textColor: 'text-gray-600',
    borderColor: 'border-gray-200',
    iconColor: 'text-gray-500',
  },
  negative: {
    icon: Frown,
    bgColor: 'bg-red-50',
    textColor: 'text-red-600',
    borderColor: 'border-red-200',
    iconColor: 'text-red-500',
  },
}

const urgencyConfig = {
  high: { color: 'text-red-500', bg: 'bg-red-100' },
  medium: { color: 'text-amber-500', bg: 'bg-amber-100' },
  low: { color: 'text-green-500', bg: 'bg-green-100' },
}

export default function SentimentBadge({ sentiment }: SentimentBadgeProps) {
  const config = sentimentConfig[sentiment.sentiment]
  const Icon = config.icon
  const urgency = urgencyConfig[sentiment.urgency as keyof typeof urgencyConfig] || urgencyConfig.low
  
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className={`flex items-center gap-2 px-3 py-1.5 rounded-full border ${config.bgColor} ${config.borderColor}`}
    >
      <Icon className={`w-4 h-4 ${config.iconColor}`} />
      <span className={`text-sm font-medium ${config.textColor}`}>
        {sentiment.emotion}
      </span>
      {sentiment.urgency === 'high' && (
        <div className={`flex items-center gap-1 ${urgency.bg} px-1.5 py-0.5 rounded-full`}>
          <AlertTriangle className={`w-3 h-3 ${urgency.color}`} />
          <span className={`text-xs font-medium ${urgency.color}`}>Urgent</span>
        </div>
      )}
    </motion.div>
  )
}
