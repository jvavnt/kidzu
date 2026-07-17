import { useState } from 'react'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { useAdminParents, useSetParentActive } from '../../hooks/useAdmin'

export function AdminParents() {
  const [page, setPage] = useState(1)
  const { data, isLoading } = useAdminParents(page)
  const setActive = useSetParentActive()

  if (isLoading || !data) {
    return <p className="text-slate-500">Loading parents...</p>
  }

  const totalPages = Math.max(1, Math.ceil(data.total / data.page_size))

  return (
    <Card className="overflow-x-auto p-0">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-slate-200 text-slate-500">
          <tr>
            <th className="px-4 py-3 font-medium">Email</th>
            <th className="px-4 py-3 font-medium">Name</th>
            <th className="px-4 py-3 font-medium">Role</th>
            <th className="px-4 py-3 font-medium">Verified</th>
            <th className="px-4 py-3 font-medium">Children</th>
            <th className="px-4 py-3 font-medium">Subscription</th>
            <th className="px-4 py-3 font-medium">Status</th>
            <th className="px-4 py-3 font-medium">Actions</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((item) => (
            <tr key={item.id} className="border-b border-slate-100 last:border-0">
              <td className="px-4 py-3 text-slate-900">{item.email}</td>
              <td className="px-4 py-3 text-slate-600">{item.full_name}</td>
              <td className="px-4 py-3 capitalize text-slate-600">{item.role}</td>
              <td className="px-4 py-3 text-slate-600">{item.is_verified ? 'Yes' : 'No'}</td>
              <td className="px-4 py-3 text-slate-600">{item.children_count}</td>
              <td className="px-4 py-3 capitalize text-slate-600">{item.subscription_status}</td>
              <td className="px-4 py-3">
                <span
                  className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                    item.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                  }`}
                >
                  {item.is_active ? 'Active' : 'Suspended'}
                </span>
              </td>
              <td className="px-4 py-3">
                <Button
                  variant={item.is_active ? 'danger' : 'secondary'}
                  onClick={() =>
                    setActive.mutate({ parentId: item.id, isActive: !item.is_active })
                  }
                  isLoading={setActive.isPending && setActive.variables?.parentId === item.id}
                >
                  {item.is_active ? 'Suspend' : 'Reactivate'}
                </Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="flex items-center justify-between px-4 py-3">
        <p className="text-xs text-slate-500">
          Page {data.page} of {totalPages} &middot; {data.total} total parents
        </p>
        <div className="flex gap-2">
          <Button
            variant="secondary"
            disabled={page <= 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            Previous
          </Button>
          <Button
            variant="secondary"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </Button>
        </div>
      </div>
    </Card>
  )
}
