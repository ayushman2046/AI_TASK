import { NavLink } from 'react-router-dom'
import { Bot, Mail, Users, Package, Activity } from 'lucide-react'
import { useState, useEffect } from 'react'
import { getHealth } from '../services/api'

const links = [
  { to: '/', label: 'Home', icon: Activity, end: true },
  { to: '/generate', label: 'Email Generator', icon: Mail },
  { to: '/users', label: 'Users', icon: Users },
  { to: '/items', label: 'Items', icon: Package },
]

export default function Navbar() {
  const [health, setHealth] = useState(null)
  const [menuOpen, setMenuOpen] = useState(false)

  useEffect(() => {
    getHealth()
      .then((data) => setHealth(data))
      .catch(() => setHealth({ status: 'error' }))
  }, [])

  const statusColor =
    health?.status === 'healthy' ? 'bg-emerald-400' :
    health?.status === 'error'   ? 'bg-red-400' :
                                   'bg-amber-400'

  return (
    <header className="sticky top-0 z-40 bg-slate-950/80 backdrop-blur-xl border-b border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <NavLink to="/" className="flex items-center gap-2.5 group">
            <div className="w-8 h-8 rounded-xl bg-brand-600 flex items-center justify-center shadow-lg shadow-brand-900/50 group-hover:bg-brand-500 transition-colors">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <span className="font-semibold text-slate-100 text-sm hidden sm:block">
              AI Email Gen
            </span>
          </NavLink>

          {/* Desktop nav */}
          <nav className="hidden md:flex items-center gap-1">
            {links.map(({ to, label, icon: Icon, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) =>
                  `flex items-center gap-2 px-3.5 py-2 rounded-lg text-sm font-medium transition-all duration-150 ` +
                  (isActive
                    ? 'bg-brand-600/20 text-brand-300 border border-brand-600/30'
                    : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800')
                }
              >
                <Icon className="w-4 h-4" />
                {label}
              </NavLink>
            ))}
          </nav>

          {/* Status indicator */}
          <div className="hidden md:flex items-center gap-2 text-xs text-slate-500">
            <span
              className={`w-2 h-2 rounded-full ${statusColor} ${health?.status === 'healthy' ? 'animate-pulse' : ''}`}
            />
            {health ? (health.status === 'healthy' ? 'API Online' : 'API Offline') : 'Checking…'}
          </div>

          {/* Mobile hamburger */}
          <button
            className="md:hidden p-2 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
            onClick={() => setMenuOpen((v) => !v)}
            aria-label="Toggle menu"
          >
            <div className="space-y-1.5">
              <span className={`block h-0.5 w-5 bg-current transition-all ${menuOpen ? 'rotate-45 translate-y-2' : ''}`} />
              <span className={`block h-0.5 w-5 bg-current transition-all ${menuOpen ? 'opacity-0' : ''}`} />
              <span className={`block h-0.5 w-5 bg-current transition-all ${menuOpen ? '-rotate-45 -translate-y-2' : ''}`} />
            </div>
          </button>
        </div>
      </div>

      {/* Mobile menu */}
      {menuOpen && (
        <div className="md:hidden border-t border-slate-800 bg-slate-950 px-4 py-3 space-y-1">
          {links.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              onClick={() => setMenuOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ` +
                (isActive
                  ? 'bg-brand-600/20 text-brand-300'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800')
              }
            >
              <Icon className="w-4 h-4" />
              {label}
            </NavLink>
          ))}
        </div>
      )}
    </header>
  )
}
