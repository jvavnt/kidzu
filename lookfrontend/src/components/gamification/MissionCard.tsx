import { useState } from 'react'
import { motion } from 'framer-motion'
import { Button } from '../ui/Button'
import { Card } from '../ui/Card'
import { useCompleteMission, useStartMission } from '../../hooks/useMissions'
import type { Mission, MissionCompleteResponse } from '../../types/api'

export function MissionCard({
  mission,
  childId,
  onCompleted,
}: {
  mission: Mission
  childId: string
  onCompleted?: (result: MissionCompleteResponse) => void
}) {
  const startMission = useStartMission()
  const completeMission = useCompleteMission()
  const [progressId, setProgressId] = useState<string | null>(null)
  const [answer, setAnswer] = useState('')
  const [showHint, setShowHint] = useState(false)
  const [result, setResult] = useState<MissionCompleteResponse | null>(null)

  async function handleBegin() {
    const progress = await startMission.mutateAsync({ missionId: mission.id, childId })
    setProgressId(progress.id)
  }

  async function handleComplete() {
    if (!progressId) return
    const res = await completeMission.mutateAsync({ missionProgressId: progressId, childId, answerText: answer })
    setResult(res)
    onCompleted?.(res)
  }

  return (
    <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
      <Card className={result ? 'border-green-300 bg-green-50' : ''}>
        <div className="flex items-center justify-between">
          <span className="rounded-full bg-brand-100 px-2.5 py-1 text-xs font-medium text-brand-700">
            Mission {mission.sequence_index + 1}
          </span>
          <span className="text-xs text-slate-500">
            +{mission.xp_reward} XP · +{mission.coin_reward} coins
          </span>
        </div>
        <h3 className="mt-2 font-semibold text-slate-900">{mission.title}</h3>
        <p className="mt-1 text-sm text-slate-700">{mission.mission_text}</p>
        {mission.mini_challenge && (
          <p className="mt-2 text-xs italic text-slate-500">🎯 {mission.mini_challenge}</p>
        )}

        {!progressId && !result && (
          <Button className="mt-4" onClick={handleBegin} isLoading={startMission.isPending}>
            Begin mission
          </Button>
        )}

        {progressId && !result && (
          <div className="mt-4 flex flex-col gap-3">
            {mission.hint_text && (
              <div>
                <button
                  onClick={() => setShowHint((v) => !v)}
                  className="text-sm font-semibold text-brand-600 hover:underline"
                >
                  {showHint ? 'Hide hint' : 'Show a hint'}
                </button>
                {showHint && <p className="mt-1 text-sm text-slate-600">{mission.hint_text}</p>}
              </div>
            )}
            <textarea
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              placeholder="Write your answer here..."
              rows={2}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
            />
            <Button onClick={handleComplete} isLoading={completeMission.isPending} disabled={!answer.trim()}>
              Complete mission
            </Button>
          </div>
        )}

        {result && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="mt-4 rounded-lg bg-white p-3 text-sm"
          >
            <p className="font-semibold text-green-700">
              Mission complete! +{result.xp_earned} XP, +{result.coins_earned} coins
            </p>
            {mission.reward_text && <p className="mt-1 text-slate-600">🎁 {mission.reward_text}</p>}
            {result.new_achievements.length > 0 && (
              <p className="mt-1 text-amber-700">New badge unlocked: {result.new_achievements.join(', ')}</p>
            )}
          </motion.div>
        )}
      </Card>
    </motion.div>
  )
}
