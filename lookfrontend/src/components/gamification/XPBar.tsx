import { motion } from 'framer-motion'
import type { GamificationProfile } from '../../types/api'

export function XPBar({ profile }: { profile: GamificationProfile }) {
  const xpIntoLevel = 100 - profile.xp_to_next_level
  const percent = Math.min(100, Math.max(0, xpIntoLevel))

  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-xs font-medium text-slate-600">
        <span>Level {profile.level}</span>
        <span>{profile.xp_to_next_level} XP to next level</span>
      </div>
      <div className="h-3 w-full overflow-hidden rounded-full bg-slate-200">
        <motion.div
          className="h-full rounded-full bg-brand-600"
          initial={{ width: 0 }}
          animate={{ width: `${percent}%` }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
        />
      </div>
      <div className="mt-2 flex items-center gap-4 text-xs text-slate-600">
        <span>🪙 {profile.coins} coins</span>
        <span>🔥 {profile.current_streak}-day streak</span>
        <span>⭐ {profile.total_xp} total XP</span>
      </div>
    </div>
  )
}
