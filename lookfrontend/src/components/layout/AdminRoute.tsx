import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../../lib/auth/AuthContext'

export function AdminRoute() {
  const { isAuthenticated, isLoading, parent } = useAuth()

  if (isLoading) {
    return <div className="flex flex-1 items-center justify-center py-24 text-slate-500">Loading...</div>
  }

  if (!isAuthenticated || parent?.role !== 'admin') {
    return <Navigate to="/" replace />
  }

  return <Outlet />
}
