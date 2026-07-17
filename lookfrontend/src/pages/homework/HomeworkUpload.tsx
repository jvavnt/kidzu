import { useState, type DragEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { useChildren } from '../../hooks/useChildren'
import { useUploadHomework } from '../../hooks/useHomework'

export function HomeworkUpload() {
  const navigate = useNavigate()
  const { data: children } = useChildren()
  const upload = useUploadHomework()
  const [childId, setChildId] = useState('')
  const [files, setFiles] = useState<File[]>([])
  const [isDragging, setIsDragging] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault()
    setIsDragging(false)
    setFiles((prev) => [...prev, ...Array.from(event.dataTransfer.files)])
  }

  async function handleSubmit() {
    setError(null)
    if (!childId) {
      setError('Please select a child.')
      return
    }
    if (files.length === 0) {
      setError('Please add at least one file.')
      return
    }
    try {
      const homework = await upload.mutateAsync({ childId, files })
      navigate(`/dashboard/homework/${homework.id}`)
    } catch {
      setError('Upload failed. Check the file type (JPG/PNG/WEBP/PDF) and size.')
    }
  }

  return (
    <div className="mx-auto max-w-2xl flex-1 px-6 py-12">
      <h1 className="mb-6 text-3xl font-bold text-slate-900">Upload homework</h1>
      <Card>
        <label className="mb-4 flex flex-col gap-1.5 text-left text-sm font-medium text-slate-700">
          Child
          <select
            value={childId}
            onChange={(e) => setChildId(e.target.value)}
            className="rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 shadow-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
          >
            <option value="">Select a child...</option>
            {children?.map((child) => (
              <option key={child.id} value={child.id}>
                {child.name}
              </option>
            ))}
          </select>
        </label>

        <motion.div
          onDragOver={(e) => {
            e.preventDefault()
            setIsDragging(true)
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          animate={{ borderColor: isDragging ? '#7c3aed' : '#cbd5e1' }}
          className="flex flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed bg-slate-50 px-6 py-10 text-center"
        >
          <p className="text-sm text-slate-600">Drag &amp; drop image or PDF files here, or</p>
          <label className="cursor-pointer font-semibold text-brand-600 hover:underline">
            browse files
            <input
              type="file"
              multiple
              accept="image/jpeg,image/png,image/webp,application/pdf"
              className="hidden"
              onChange={(e) => setFiles((prev) => [...prev, ...Array.from(e.target.files ?? [])])}
            />
          </label>
        </motion.div>

        {files.length > 0 && (
          <ul className="mt-4 space-y-1 text-left text-sm text-slate-600">
            {files.map((file, index) => (
              <li key={`${file.name}-${index}`} className="flex items-center justify-between">
                <span>
                  {file.name} ({Math.round(file.size / 1024)} KB)
                </span>
                <button
                  onClick={() => setFiles((prev) => prev.filter((_, i) => i !== index))}
                  className="text-red-500 hover:underline"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}

        {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

        <Button className="mt-6 w-full" onClick={handleSubmit} isLoading={upload.isPending}>
          Upload homework
        </Button>
      </Card>
    </div>
  )
}
