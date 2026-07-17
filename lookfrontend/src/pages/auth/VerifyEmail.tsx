import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Card } from '../../components/ui/Card'
import { apiClient } from '../../lib/apiClient'

type Status = 'verifying' | 'success' | 'error'

export function VerifyEmail() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token')
  const [status, setStatus] = useState<Status>('verifying')

  useEffect(() => {
    if (!token) {
      setStatus('error')
      return
    }
    let cancelled = false
    apiClient
      .post('/auth/verify-email', { token })
      .then(() => {
        if (!cancelled) setStatus('success')
      })
      .catch(() => {
        if (!cancelled) setStatus('error')
      })
    return () => {
      cancelled = true
    }
  }, [token])

  return (
    <div className="mx-auto flex max-w-md flex-1 flex-col justify-center px-6 py-20">
      <Card className="text-center">
        {status === 'verifying' && <p className="text-slate-600">Verifying your email...</p>}
        {status === 'success' && (
          <>
            <h1 className="mb-2 text-2xl font-bold text-slate-900">Email verified</h1>
            <p className="text-sm text-slate-600">Thanks! Your email has been verified.</p>
          </>
        )}
        {status === 'error' && (
          <>
            <h1 className="mb-2 text-2xl font-bold text-slate-900">Verification failed</h1>
            <p className="text-sm text-slate-600">
              This link is invalid or has expired. You can request a new one from your dashboard.
            </p>
          </>
        )}
        <Link to="/dashboard" className="mt-6 inline-block font-semibold text-brand-600 hover:underline">
          Go to dashboard
        </Link>
      </Card>
    </div>
  )
}
