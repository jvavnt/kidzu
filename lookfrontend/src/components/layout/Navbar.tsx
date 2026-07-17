import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../lib/auth/AuthContext'
import { Button } from '../ui/Button'

export function Navbar() {
  const { isAuthenticated, parent, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/')
  }

  return (
    <header className="border-b border-slate-200 bg-white/80 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link to="/" className="text-lg font-bold text-brand-700">
          Kidzu AI
        </Link>
        <nav className="flex items-center gap-6 text-sm font-medium text-slate-600">
          <Link to="/pricing" className="hover:text-slate-900">
            Pricing
          </Link>
          {isAuthenticated ? (
            <>
              <Link to="/dashboard" className="hover:text-slate-900">
                Dashboard
              </Link>
              {parent?.role === 'admin' && (
                <Link to="/admin" className="hover:text-slate-900">
                  Admin
                </Link>
              )}
              <Button variant="secondary" onClick={handleLogout}>
                Log out
              </Button>
            </>
          ) : (
            <>
              <Link to="/login" className="hover:text-slate-900">
                Log in
              </Link>
              <Link to="/register">
                <Button>Get started</Button>
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}
