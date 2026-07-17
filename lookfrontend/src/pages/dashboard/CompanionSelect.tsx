import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { CompanionCard } from '../../components/gamification/CompanionCard'
import { useChild } from '../../hooks/useChildren'
import { useCompanionCatalog, useCurrentCompanion, useSelectCompanion } from '../../hooks/useCompanions'
import type { CompanionType } from '../../types/api'

export function CompanionSelect() {
  const { childId } = useParams<{ childId: string }>()
  const navigate = useNavigate()
  const { data: child } = useChild(childId)
  const { data: catalog, isLoading } = useCompanionCatalog()
  const { data: current } = useCurrentCompanion(childId)
  const selectCompanion = useSelectCompanion()
  const [chosen, setChosen] = useState<CompanionType | null>(null)

  const selectedType = chosen ?? current?.companion_type ?? null

  async function handleConfirm() {
    if (!childId || !selectedType) return
    await selectCompanion.mutateAsync({ childId, companionType: selectedType })
    navigate('/dashboard')
  }

  return (
    <div className="mx-auto max-w-4xl flex-1 px-6 py-12">
      <h1 className="mb-2 text-3xl font-bold text-slate-900">
        Choose {child ? `${child.name}'s` : 'a'} companion
      </h1>
      <p className="mb-6 text-sm text-slate-600">
        This friendly companion will guide every homework adventure.
      </p>

      {isLoading && <p className="text-slate-500">Loading companions...</p>}

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {catalog?.map((companion) => (
          <CompanionCard
            key={companion.companion_type}
            companion={companion}
            selected={selectedType === companion.companion_type}
            onSelect={setChosen}
          />
        ))}
      </div>

      <Card className="mt-6 flex items-center justify-between">
        <p className="text-sm text-slate-600">
          {selectedType ? 'Great choice! You can change this anytime.' : 'Pick a companion to continue.'}
        </p>
        <div className="flex gap-3">
          <Button variant="secondary" onClick={() => navigate('/dashboard')}>
            Skip for now
          </Button>
          <Button onClick={handleConfirm} isLoading={selectCompanion.isPending} disabled={!selectedType}>
            Confirm companion
          </Button>
        </div>
      </Card>
    </div>
  )
}
