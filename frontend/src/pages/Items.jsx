import { useState, useEffect, useCallback } from 'react'
import { Package, Plus, Trash2, Loader2, RefreshCw, AlertCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import { getItems, createItem, deleteItem } from '../services/api'

function ItemCard({ item, onDelete }) {
  const [deleting, setDeleting] = useState(false)

  const handleDelete = async () => {
    if (!confirm(`Delete item "${item.name}"?`)) return
    setDeleting(true)
    try {
      await deleteItem(item._id)
      toast.success(`Item "${item.name}" deleted`)
      onDelete(item._id)
    } catch (err) {
      toast.error(err.message)
    } finally {
      setDeleting(false)
    }
  }

  const created = item.created_at ? new Date(item.created_at).toLocaleDateString() : '—'

  return (
    <div className="card group hover:border-slate-700 transition-colors">
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="w-9 h-9 rounded-lg bg-violet-600/20 border border-violet-600/30 flex items-center justify-center text-violet-400 flex-shrink-0 mt-0.5">
            <Package className="w-4 h-4" />
          </div>
          <div>
            <p className="font-medium text-slate-100">{item.name}</p>
            {item.description && (
              <p className="text-sm text-slate-400 mt-0.5 line-clamp-2">{item.description}</p>
            )}
            <p className="text-xs text-slate-600 mt-1">Created {created}</p>
          </div>
        </div>
        <button
          onClick={handleDelete}
          disabled={deleting}
          className="btn-danger opacity-0 group-hover:opacity-100 flex-shrink-0"
          title="Delete item"
        >
          {deleting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Trash2 className="w-3.5 h-3.5" />}
        </button>
      </div>
    </div>
  )
}

export default function Items() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({ name: '', description: '' })

  const fetchItems = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getItems()
      setItems(data.items || data || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchItems() }, [fetchItems])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.name.trim()) return toast.error('Item name is required')
    setSubmitting(true)
    try {
      const data = await createItem(form)
      setItems((prev) => [data.item || data, ...prev])
      setForm({ name: '', description: '' })
      setShowForm(false)
      toast.success('Item created!')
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
            <span className="w-9 h-9 bg-violet-600/20 border border-violet-600/30 rounded-xl flex items-center justify-center">
              <Package className="w-5 h-5 text-violet-400" />
            </span>
            Items
          </h1>
          <p className="mt-1 text-sm text-slate-400">Manage items stored in the system.</p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={fetchItems} className="btn-secondary !px-3 !py-2" title="Refresh">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          <button onClick={() => setShowForm((v) => !v)} className="btn-primary">
            <Plus className="w-4 h-4" />
            Add Item
          </button>
        </div>
      </div>

      {/* Create form */}
      {showForm && (
        <form onSubmit={handleSubmit} className="card space-y-4">
          <h2 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <Package className="w-4 h-4 text-brand-400" />
            New Item
          </h2>
          <div>
            <label className="label" htmlFor="itemName">Name <span className="text-red-400">*</span></label>
            <input
              id="itemName"
              type="text"
              value={form.name}
              onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
              placeholder="Item name"
              className="input"
            />
          </div>
          <div>
            <label className="label" htmlFor="itemDesc">Description</label>
            <textarea
              id="itemDesc"
              value={form.description}
              onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))}
              placeholder="Optional description…"
              rows={3}
              className="input resize-none"
            />
          </div>
          <div className="flex gap-3">
            <button type="submit" disabled={submitting} className="btn-primary">
              {submitting ? <><Loader2 className="w-4 h-4 animate-spin" /> Creating…</> : <>Create Item</>}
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
          Loading items…
        </div>
      ) : items.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-slate-500 gap-3">
          <Package className="w-10 h-10 opacity-30" />
          <p className="text-sm">No items found. Create one to get started.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((item) => (
            <ItemCard
              key={item._id}
              item={item}
              onDelete={(id) => setItems((prev) => prev.filter((x) => x._id !== id))}
            />
          ))}
        </div>
      )}

      {items.length > 0 && (
        <p className="text-xs text-slate-600 text-right">{items.length} item{items.length !== 1 ? 's' : ''}</p>
      )}
    </div>
  )
}
