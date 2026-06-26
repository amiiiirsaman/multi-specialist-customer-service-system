import { motion } from 'framer-motion'

interface AgentAvatarProps {
  name: string
  avatar: string
  color: string
  size?: 'sm' | 'md' | 'lg'
}

const sizeClasses = {
  sm: 'w-8 h-8 text-lg',
  md: 'w-10 h-10 text-xl',
  lg: 'w-14 h-14 text-2xl',
}

export default function AgentAvatar({
  name,
  avatar,
  color,
  size = 'md',
}: AgentAvatarProps) {
  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      className={`${sizeClasses[size]} rounded-full flex items-center justify-center shadow-sm`}
      style={{ backgroundColor: color }}
      title={name}
    >
      <span>{avatar}</span>
    </motion.div>
  )
}
