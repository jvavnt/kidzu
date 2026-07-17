import { useState } from 'react'
import { Card } from '../../components/ui/Card'
import { useChildren } from '../../hooks/useChildren'
import { useLearningReport } from '../../hooks/useLearningReport'

export function LearningReport() {
  const { data: children } = useChildren()
  const [childId, setChildId] = useState('')
  const { data: report, isLoading } = useLearningReport(childId || undefined)

  return (
    <div className="mx-auto max-w-4xl flex-1 px-6 py-12">
      <h1 className="mb-6 text-3xl font-bold text-slate-900">Learning report</h1>

      <label className="mb-6 flex max-w-xs flex-col gap-1.5 text-sm font-medium text-slate-700">
        Child
        <select
          value={childId}
          onChange={(e) => setChildId(e.target.value)}
          className="rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 shadow-sm"
        >
          <option value="">Select a child...</option>
          {children?.map((child) => (
            <option key={child.id} value={child.id}>
              {child.name}
            </option>
          ))}
        </select>
      </label>

      {childId && isLoading && <p className="text-slate-500">Loading...</p>}

      {report && (
        <>
          <div className="mb-6 grid gap-4 sm:grid-cols-3">
            <Card>
              <p className="text-sm text-slate-500">Homework completed</p>
              <p className="mt-2 text-3xl font-bold text-slate-900">{report.total_homework}</p>
            </Card>
            <Card>
              <p className="text-sm text-slate-500">Practice attempts</p>
              <p className="mt-2 text-3xl font-bold text-slate-900">{report.total_practice_attempts}</p>
            </Card>
            <Card>
              <p className="text-sm text-slate-500">Overall accuracy</p>
              <p className="mt-2 text-3xl font-bold text-slate-900">
                {Math.round(report.overall_accuracy * 100)}%
              </p>
            </Card>
          </div>

          <Card className="overflow-x-auto p-0">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="px-4 py-3 font-medium">Subject</th>
                  <th className="px-4 py-3 font-medium">Topic</th>
                  <th className="px-4 py-3 font-medium">Mastery</th>
                  <th className="px-4 py-3 font-medium">Attempts</th>
                  <th className="px-4 py-3 font-medium">Last practiced</th>
                </tr>
              </thead>
              <tbody>
                {report.progress.map((row) => (
                  <tr key={`${row.subject}-${row.topic}`} className="border-b border-slate-100 last:border-0">
                    <td className="px-4 py-3 text-slate-900">{row.subject}</td>
                    <td className="px-4 py-3 text-slate-600">{row.topic}</td>
                    <td className="px-4 py-3 text-slate-600">{Math.round(row.mastery_score * 100)}%</td>
                    <td className="px-4 py-3 text-slate-600">{row.attempts_count}</td>
                    <td className="px-4 py-3 text-slate-600">
                      {row.last_practiced_at ? new Date(row.last_practiced_at).toLocaleDateString() : '—'}
                    </td>
                  </tr>
                ))}
                {report.progress.length === 0 && (
                  <tr>
                    <td colSpan={5} className="px-4 py-6 text-center text-slate-500">
                      No practice history yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </Card>
        </>
      )}
    </div>
  )
}
