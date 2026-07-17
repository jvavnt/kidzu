import { Link, useParams } from 'react-router-dom'
import { Card } from '../../components/ui/Card'
import { AchievementBadge } from '../../components/gamification/AchievementBadge'
import { XPBar } from '../../components/gamification/XPBar'
import { useChild } from '../../hooks/useChildren'
import { useAchievements, useGamificationProfile } from '../../hooks/useGamification'
import { useStoryHistory } from '../../hooks/useStory'

export function Achievements() {
  const { childId } = useParams<{ childId: string }>()
  const { data: child } = useChild(childId)
  const { data: profile } = useGamificationProfile(childId)
  const { data: achievements, isLoading } = useAchievements(childId)
  const { data: stories } = useStoryHistory(childId)

  return (
    <div className="mx-auto max-w-3xl flex-1 px-6 py-12">
      <h1 className="mb-6 text-3xl font-bold text-slate-900">{child ? `${child.name}'s` : ''} Progress</h1>

      {profile && (
        <Card className="mb-6">
          <XPBar profile={profile} />
        </Card>
      )}

      <Card className="mb-6">
        <h2 className="mb-3 font-semibold text-slate-900">Badges</h2>
        {isLoading && <p className="text-sm text-slate-500">Loading badges...</p>}
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
          {achievements?.map((achievement) => (
            <AchievementBadge key={achievement.badge_id} achievement={achievement} />
          ))}
        </div>
      </Card>

      <Card>
        <h2 className="mb-3 font-semibold text-slate-900">Adventure history</h2>
        {stories?.length === 0 && <p className="text-sm text-slate-500">No adventures yet.</p>}
        <ul className="space-y-2 text-sm">
          {stories?.map((story) => (
            <li key={story.id}>
              <Link to={`/dashboard/story/${story.id}`} className="font-medium text-brand-600 hover:underline">
                {story.title}
              </Link>
              <span className="ml-2 text-xs text-slate-500">{new Date(story.created_at).toLocaleDateString()}</span>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  )
}
