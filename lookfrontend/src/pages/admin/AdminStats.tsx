import { Card } from '../../components/ui/Card'
import { useAdminStats } from '../../hooks/useAdmin'

export function AdminStats() {
  const { data: stats, isLoading } = useAdminStats()

  if (isLoading || !stats) {
    return <p className="text-slate-500">Loading stats...</p>
  }

  const cards = [
    { label: 'Total parents', value: stats.total_parents },
    { label: 'Verified parents', value: stats.verified_parents },
    { label: 'Total children', value: stats.total_children },
    { label: 'Active subscriptions', value: stats.active_subscriptions },
  ]

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {cards.map((card) => (
        <Card key={card.label}>
          <p className="text-sm text-slate-500">{card.label}</p>
          <p className="mt-2 text-3xl font-bold text-slate-900">{card.value}</p>
        </Card>
      ))}
    </div>
  )
}
