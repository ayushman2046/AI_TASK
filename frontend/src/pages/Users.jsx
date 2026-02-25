import { useState, useEffect, useCallback } from 'react'
import { Users as UsersIcon, Plus, Trash2, Loader2, RefreshCw, AlertCircle, User } from 'lucide-react'
import toast from 'react-hot-toast'
import { getUsers, createUser, deleteUser } from '../services/api'

function UserCard({ user, onDelete }) {
  const [deleting, setDeleting] = useState(false)

  const handleDelete = async () => {
    if (!confirm(`Delete user "${user.username}"?`)) return
    setDeleting(true)
    try {
      await deleteUser(user._id)
      toast.success(`User "${user.username}" deleted`)
      onDelete(user._id)
    } catch (err) {
      toast.error(err.message)
    } finally {
      setDeleting(false)
    }
  }

  const initials = user.username?.slice(0, 2).toUpperCase() || '??'
  const created = user.created_at ? new Date(user.created_at).toLocaleDateString() : '—'

  return (
    <div className="card flex items-start justify-between gap-4 group hover:border-slate-700 transition-colors">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-full bg-brand-600/20 border border-brand-600/30 flex items-center justify-center text-brand-300 text-sm font-semibold flex-shrink-0">
          {initials}
        </div>
        <div>
          <p className="font-medium text-slate-100">{user.username}</p>
          <p className="text-sm text-slate-400">{user.email}</p>
          <p className="text-xs text-slate-600 mt-0.5">Created {created}</p>
        </div>
      </div>
      <button
        onClick={handleDelete}
        disabled={deleting}
        className="btn-danger opacity-0 group-hover:opacity-100 flex-shrink-0"
        title="Delete user"
      >
        {deleting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Trash2 className="w-3.5 h-3.5" />}
      </button>
    </div>
  )
}

export default function Users() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({ username: '', email: '' })

  const fetchUsers = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getUsers()
      setUsers(data.users || data || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchUsers() }, [fetchUsers])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.username.trim() || !form.email.trim()) {
      return toast.error('Username and email are required')
    }
    setSubmitting(true)
    try {
      const data = await createUser(form)
      setUsers((prev) => [data.user || data, ...prev])
      setForm({ username: '', email: '' })
      setShowForm(false)
      toast.success('User created!')
    } catch (err) {
      toast.error(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-100 flex items-center gap-3">
            <span className="w-9 h-9 bg-indigo-600/20 border border-indigo-600/30 rounded-xl flex items-center justify-center">
              <UsersIcon className="w-5 h-5 text-indigo-400" />
            </span>
            Users
          </h1>
          <p className="mt-1 text-sm text-slate-400">Manage registered users in the system.</p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={fetchUsers} className="btn-secondary !px-3 !py-2" title="Refresh">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          <button onClick={() => setShowForm((v) => !v)} className="btn-primary">
            <Plus className="w-4 h-4" />
            Add User
          </button>
        </div>
      </div>

      {/* Create form */}
      {showForm && (
        <form onSubmit={handleSubmit} className="card space-y-4">
          <h2 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <User className="w-4 h-4 text-brand-400" />
            New User
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="label" htmlFor="username">Username</label>
              <input
                id="username"
                type="text"
                value={form.username}
                onChange={(e) => setForm((f) => ({ ...f, username: e.target.value }))}
                placeholder="johndoe"
                className="input"
                minLength={3}
              />
            </div>
            <div>
              <label className="label" htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                value={form.email}
                onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
                placeholder="john@example.com"
                className="input"
              />
            </div>
          </div>
          <div className="flex gap-3">
            <button type="submit" disabled={submitting} className="btn-primary">
              {submitting ? <><Loader2 className="w-4 h-4 animate-spin" /> Creating…</> : <>Create User</>}
            </button>
            <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Error */}
      {error && (
        <div className="flex items-center gap-3 p-4 bg-red-950/40 border border-red-800/50 rounded-xl text-red-300 text-sm">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          {error}
        </div>
      )}

      {/* List */}
      {loading ? (
        <div className="flex items-center justify-center py-20 text-slate-500">
          <Loader2 className="w-6 h-6 animate-spin mr-3" />
          Loading users…
        </div>
      ) : users.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-slate-500 gap-3">
          <UsersIcon className="w-10 h-10 opacity-30" />
          <p className="text-sm">No users found. Create one to get started.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {users.map((u) => (
            <UserCard
              key={u._id}
              user={u}
              onDelete={(id) => setUsers((prev) => prev.filter((x) => x._id !== id))}
            />
          ))}
        </div>
      )}

      {users.length > 0 && (
        <p className="text-xs text-slate-600 text-right">{users.length} user{users.length !== 1 ? 's' : ''}</p>
      )}
    </div>
  )
}
