import { motion } from 'framer-motion'
import { useParams } from 'react-router-dom'
import { Card } from '../../components/ui/Card'
import { MissionCard } from '../../components/gamification/MissionCard'
import { useStoryDetail } from '../../hooks/useStory'
import { useGamificationProfile } from '../../hooks/useGamification'
import { XPBar } from '../../components/gamification/XPBar'

const WORLD_LABELS: Record<string, string> = {
  treasure_hunt: '🗺️ Treasure Hunt',
  space_mission: '🚀 Space Mission',
  magic_forest: '🌲 Magic Forest',
  time_travel: '⏳ Time Travel',
  world_explorer: '🌍 World Explorer',
  robot_factory: '🤖 Robot Factory',
  mystery_quest: '❓ Mystery Quest',
}

export function StoryView() {
  const { storyId } = useParams<{ storyId: string }>()
  const { data: story, isLoading } = useStoryDetail(storyId)
  const { data: profile } = useGamificationProfile(story?.child_id)

  if (isLoading || !story) {
    return <div className="flex flex-1 items-center justify-center py-24 text-slate-500">Loading adventure...</div>
  }

  return (
    <div className="mx-auto max-w-3xl flex-1 px-6 py-12">
      <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
        <span className="text-sm font-semibold text-brand-600">{WORLD_LABELS[story.world] ?? story.world}</span>
        <h1 className="mt-1 text-3xl font-bold text-slate-900">{story.title}</h1>
      </motion.div>

      {profile && (
        <Card className="mt-4">
          <XPBar profile={profile} />
        </Card>
      )}

      <Card className="mt-6">
        {story.companion_intro && (
          <p className="mb-3 rounded-lg bg-brand-50 p-3 text-sm italic text-brand-800">{story.companion_intro}</p>
        )}
        <p className="text-slate-700">{story.narrative}</p>
      </Card>

      <div className="mt-6 grid gap-4">
        {story.missions.map((mission) => (
          <MissionCard key={mission.id} mission={mission} childId={story.child_id} />
        ))}
      </div>
    </div>
  )
}
