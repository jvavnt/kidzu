import { useEffect, useState, type FormEvent } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Card } from '../../components/ui/Card'
import { Input } from '../../components/ui/Input'
import { useChild, useCreateChild, useUpdateChild } from '../../hooks/useChildren'

export function ChildForm() {
  const { childId } = useParams<{ childId: string }>()
  const isEditing = !!childId
  const navigate = useNavigate()

  const { data: existingChild, isLoading } = useChild(childId)
  const createChild = useCreateChild()
  const updateChild = useUpdateChild(childId ?? '')

  const [name, setName] = useState('')
  const [dateOfBirth, setDateOfBirth] = useState('')
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (existingChild) {
      setName(existingChild.name)
      setDateOfBirth(existingChild.date_of_birth)
    }
  }, [existingChild])

  const isSubmitting = createChild.isPending || updateChild.isPending

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError(null)
    try {
      if (isEditing) {
        await updateChild.mutateAsync({ name, date_of_birth: dateOfBirth })
        navigate('/dashboard')
      } else {
        const newChild = await createChild.mutateAsync({ name, date_of_birth: dateOfBirth })
        navigate(`/dashboard/children/${newChild.id}/companion`)
      }
    } catch {
      setError('Something went wrong. Please try again.')
    }
  }

  if (isEditing && isLoading) {
    return <div className="flex flex-1 items-center justify-center py-24 text-slate-500">Loading...</div>
  }

  return (
    <div className="mx-auto flex max-w-md flex-1 flex-col justify-center px-6 py-20">
      <Card>
        <h1 className="mb-6 text-2xl font-bold text-slate-900">
          {isEditing ? 'Edit child' : 'Add a child'}
        </h1>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <Input
            label="Name"
            name="name"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <Input
            label="Date of birth"
            name="date_of_birth"
            type="date"
            required
            value={dateOfBirth}
            onChange={(e) => setDateOfBirth(e.target.value)}
          />
          {error && <p className="text-sm text-red-600">{error}</p>}
          <div className="flex gap-3">
            <Button
              type="button"
              variant="secondary"
              className="flex-1"
              onClick={() => navigate('/dashboard')}
            >
              Cancel
            </Button>
            <Button type="submit" isLoading={isSubmitting} className="flex-1">
              {isEditing ? 'Save changes' : 'Add child'}
            </Button>
          </div>
        </form>
      </Card>
    </div>
  )
}
