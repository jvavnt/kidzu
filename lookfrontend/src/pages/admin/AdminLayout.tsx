import { NavLink, Outlet } from 'react-router-dom'

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-2 text-sm font-medium ${
    isActive ? 'bg-brand-600 text-white' : 'text-slate-600 hover:bg-slate-100'
  }`

export function AdminLayout() {
  return (
    <div className="mx-auto max-w-6xl flex-1 px-6 py-12">
      <h1 className="mb-6 text-3xl font-bold text-slate-900">Admin panel</h1>
      <nav className="mb-8 flex gap-2 border-b border-slate-200 pb-4">
        <NavLink to="/admin" end className={linkClass}>
          Overview
        </NavLink>
        <NavLink to="/admin/parents" className={linkClass}>
          Parents
        </NavLink>
      </nav>
      <Outlet />
    </div>
  )
}
