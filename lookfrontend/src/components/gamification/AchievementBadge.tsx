import type { Achievement } from '../../types/api'

export function AchievementBadge({ achievement }: { achievement: Achievement }) {
  return (
    <div
      className={`flex flex-col items-center gap-1 rounded-xl border p-3 text-center ${
        achievement.earned ? 'border-amber-300 bg-amber-50' : 'border-slate-200 bg-slate-50 opacity-50'
      }`}
    >
      <span className="text-3xl">{achievement.icon}</span>
      <span className="text-xs font-semibold text-slate-900">{achievement.name}</span>
      <span className="text-[11px] text-slate-500">{achievement.description}</span>
    </div>
  )
}
