import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { useAuth } from '../../lib/auth/AuthContext'
import { apiClient } from '../../lib/apiClient'
import { useChildren, useDeleteChild } from '../../hooks/useChildren'
import { useSubscription } from '../../hooks/useSubscription'
import { useCurrentCompanion } from '../../hooks/useCompanions'
import { useGamificationProfile } from '../../hooks/useGamification'

function calculateAge(dateOfBirth: string): number {
  const dob = new Date(dateOfBirth)
  const diff = Date.now() - dob.getTime()
  return Math.max(0, Math.floor(diff / (1000 * 60 * 60 * 24 * 365.25)))
}

const COMPANION_AVATARS: Record<string, string> = {
  robot: '🤖',
  dragon: '🐉',
  astronaut: '🧑‍🚀',
  pirate: '🏴‍☠️',
  scientist: '🧑‍🔬',
  wizard: '🧙',
  talking_cat: '🐱',
  talking_dog: '🐶',
}

function ChildAdventureSummary({ childId }: { childId: string }) {
  const { data: companion } = useCurrentCompanion(childId)
  const { data: profile } = useGamificationProfile(childId)

  if (!companion && !profile) return null

  return (
    <div className="mt-3 flex items-center gap-2 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-600">
      {companion && <span className="text-lg">{COMPANION_AVATARS[companion.companion_type] ?? '🤖'}</span>}
      {profile && (
        <span>
          Level {profile.level} · ⭐ {profile.total_xp} XP · 🪙 {profile.coins} · 🔥 {profile.current_streak}d streak
        </span>
      )}
    </div>
  )
}

export function DashboardHome() {
  const { parent } = useAuth()
  const { data: children, isLoading } = useChildren()
  const { data: subscription } = useSubscription()
  const deleteChild = useDeleteChild()
  const [resendMessage, setResendMessage] = useState<string | null>(null)

  async function handleResend() {
    setResendMessage(null)
    try {
      const res = await apiClient.post<{ message: string }>('/auth/resend-verification')
      setResendMessage(res.data.message)
    } catch {
      setResendMessage('Please wait a moment before requesting another email.')
    }
  }

  return (
    <div className="mx-auto max-w-5xl flex-1 px-6 py-12">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">Welcome, {parent?.full_name}</h1>
          <p className="mt-1 text-sm text-slate-600">
            Plan: <span className="font-medium capitalize">{subscription?.plan ?? 'free'}</span>
            {' · '}
            Status: <span className="font-medium capitalize">{subscription?.status ?? 'free'}</span>
          </p>
        </div>
        <div className="flex gap-3">
          <Link to="/dashboard/learning-report">
            <Button variant="secondary">Learning report</Button>
          </Link>
          <Link to="/dashboard/homework">
            <Button variant="secondary">Homework</Button>
          </Link>
          <Link to="/dashboard/children/new">
            <Button>Add child</Button>
          </Link>
        </div>
      </div>

      {parent && !parent.is_verified && (
        <Card className="mb-8 border-amber-300 bg-amber-50">
          <p className="text-sm text-amber-800">
            Please verify your email address.{' '}
            <button onClick={handleResend} className="font-semibold underline">
              Resend verification email
            </button>
          </p>
          {resendMessage && <p className="mt-2 text-xs text-amber-700">{resendMessage}</p>}
        </Card>
      )}

      {isLoading && <p className="text-slate-500">Loading children...</p>}

      {!isLoading && children?.length === 0 && (
        <Card className="text-center text-slate-600">
          You haven't added any children yet.{' '}
          <Link to="/dashboard/children/new" className="font-semibold text-brand-600 hover:underline">
            Add your first child
          </Link>
          .
        </Card>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {children?.map((child) => (
          <Card key={child.id}>
            <h3 className="text-lg font-semibold text-slate-900">{child.name}</h3>
            <p className="mt-1 text-sm text-slate-600">{calculateAge(child.date_of_birth)} years old</p>
            <ChildAdventureSummary childId={child.id} />
            <div className="mt-4 flex flex-wrap gap-2">
              <Link to={`/dashboard/children/${child.id}/companion`}>
                <Button variant="secondary">Companion</Button>
              </Link>
              <Link to={`/dashboard/children/${child.id}/achievements`}>
                <Button variant="secondary">Progress</Button>
              </Link>
              <Link to={`/dashboard/children/${child.id}/edit`}>
                <Button variant="secondary">Edit</Button>
              </Link>
              <Button
                variant="danger"
                onClick={() => deleteChild.mutate(child.id)}
                isLoading={deleteChild.isPending && deleteChild.variables === child.id}
              >
                Delete
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
