import { Link } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { useDeleteHomework, useHomeworkList } from '../../hooks/useHomework'
import type { HomeworkStatus } from '../../types/api'

const STATUS_STYLES: Record<HomeworkStatus, string> = {
  uploaded: 'bg-slate-100 text-slate-700',
  processing: 'bg-amber-100 text-amber-700',
  ocr_done: 'bg-blue-100 text-blue-700',
  analyzed: 'bg-green-100 text-green-700',
  failed: 'bg-red-100 text-red-700',
}

export function HomeworkHistory() {
  const { data: items, isLoading } = useHomeworkList()
  const deleteHomework = useDeleteHomework()

  return (
    <div className="mx-auto max-w-4xl flex-1 px-6 py-12">
      <div className="mb-8 flex items-center justify-between">
        <h1 className="text-3xl font-bold text-slate-900">Homework history</h1>
        <Link to="/dashboard/homework/upload">
          <Button>Upload homework</Button>
        </Link>
      </div>

      {isLoading && <p className="text-slate-500">Loading...</p>}
      {!isLoading && items?.length === 0 && (
        <Card className="text-center text-slate-600">No homework uploaded yet.</Card>
      )}

      <div className="grid gap-4">
        {items?.map((item) => (
          <Card key={item.id} className="flex items-center justify-between">
            <div>
              <p className="font-semibold text-slate-900">{item.subject ?? 'Not analyzed yet'}</p>
              <p className="text-xs text-slate-500">
                {item.file_count} file{item.file_count === 1 ? '' : 's'} &middot;{' '}
                {new Date(item.created_at).toLocaleDateString()}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <span className={`rounded-full px-2.5 py-1 text-xs font-medium ${STATUS_STYLES[item.status]}`}>
                {item.status.replace('_', ' ')}
              </span>
              <Link to={`/dashboard/homework/${item.id}`}>
                <Button variant="secondary">View</Button>
              </Link>
              <Button variant="danger" onClick={() => deleteHomework.mutate(item.id)}>
                Delete
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
