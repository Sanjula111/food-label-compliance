import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Search, Filter, Trash2, Eye, Download, ChevronRight,
  FileImage, FileText, Clock, Loader2, Upload, RefreshCw
} from 'lucide-react'
import toast from 'react-hot-toast'
import { labelsAPI, reportsAPI } from '../services/api'

const STATUS_STYLES = {
  PASS: 'status-pass',
  FAIL: 'status-fail',
  WARNING: 'status-warning',
  completed: 'status-warning',
  processing: 'status-warning',
  failed: 'status-fail',
}

export default function HistoryPage() {
  const [labels, setLabels] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('all')
  const [deleting, setDeleting] = useState(null)
  const navigate = useNavigate()

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await labelsAPI.list(0, 50)
      setLabels(data)
    } catch {
      toast.error('Failed to load history')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleDelete = async (id, e) => {
    e.stopPropagation()
    if (!confirm('Delete this label and its results?')) return
    setDeleting(id)
    try {
      await labelsAPI.delete(id)
      setLabels(prev => prev.filter(l => l.id !== id))
      toast.success('Label deleted')
    } catch {
      toast.error('Failed to delete')
    } finally {
      setDeleting(null)
    }
  }

  const handleDownload = async (id, e) => {
    e.stopPropagation()
    try {
      const res = await reportsAPI.download(id)
      const url = URL.createObjectURL(new Blob([res.data]))
      const a = document.createElement('a')
      a.href = url; a.download = `report_${id}.pdf`; a.click()
      URL.revokeObjectURL(url)
    } catch {
      toast.error('Report not available yet')
    }
  }

  const filtered = labels.filter(l => {
    const matchSearch = !search || l.original_filename?.toLowerCase().includes(search.toLowerCase())
    const matchFilter = filter === 'all' || l.status?.toLowerCase() === filter.toLowerCase()
    return matchSearch && matchFilter
  })

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-display font-bold text-white">Label History</h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
            {labels.length} label{labels.length !== 1 ? 's' : ''} uploaded
          </p>
        </div>
        <div className="flex gap-3">
          <button onClick={load} className="btn-secondary">
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          </button>
          <button onClick={() => navigate('/upload')} className="btn-primary">
            <Upload size={16} /> New Upload
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 min-w-48 max-w-sm">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2"
            style={{ color: 'var(--text-muted)' }} />
          <input
            value={search} onChange={e => setSearch(e.target.value)}
            placeholder="Search by filename..."
            className="input-field pl-9"
          />
        </div>
        <div className="flex gap-2">
          {['all', 'PASS', 'FAIL', 'WARNING'].map(f => (
            <button key={f} onClick={() => setFilter(f)}
              className="px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200"
              style={{
                background: filter === f ? 'rgba(99,102,241,0.25)' : 'rgba(255,255,255,0.04)',
                border: `1px solid ${filter === f ? 'rgba(99,102,241,0.4)' : 'rgba(255,255,255,0.08)'}`,
                color: filter === f ? 'white' : 'var(--text-muted)',
              }}>
              {f === 'all' ? 'All' : f}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-48">
            <Loader2 size={32} className="animate-spin text-indigo-400" />
          </div>
        ) : filtered.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-center">
            <FileImage size={48} className="mb-4" style={{ color: 'var(--text-muted)' }} />
            <p className="text-white font-semibold">
              {search ? 'No results found' : 'No labels uploaded yet'}
            </p>
            <p className="text-sm mt-1" style={{ color: 'var(--text-muted)' }}>
              {search ? 'Try a different search term' : 'Upload your first food label to begin'}
            </p>
            {!search && (
              <button onClick={() => navigate('/upload')} className="btn-primary mt-4">
                <Upload size={16} /> Upload Label
              </button>
            )}
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                {['Label File', 'Type', 'Size', 'Status', 'Date', 'Actions'].map(h => (
                  <th key={h} className="px-5 py-4 text-left text-xs font-semibold uppercase tracking-wider"
                    style={{ color: 'var(--text-muted)' }}>
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.map((label, i) => (
                <tr key={label.id}
                  onClick={() => navigate(`/results/${label.id}`)}
                  className="cursor-pointer transition-all duration-150"
                  style={{
                    borderBottom: i < filtered.length - 1 ? '1px solid rgba(255,255,255,0.04)' : 'none',
                  }}
                  onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.03)'}
                  onMouseOut={(e) => e.currentTarget.style.background = 'transparent'}
                >
                  <td className="px-5 py-4">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0"
                        style={{ background: 'rgba(99,102,241,0.12)' }}>
                        {label.file_type === 'pdf'
                          ? <FileText size={16} className="text-indigo-400" />
                          : <FileImage size={16} className="text-indigo-400" />
                        }
                      </div>
                      <span className="text-sm font-medium text-white truncate max-w-48">
                        {label.original_filename || label.filename}
                      </span>
                    </div>
                  </td>
                  <td className="px-5 py-4">
                    <span className="text-xs uppercase font-mono px-2 py-0.5 rounded"
                      style={{ background: 'rgba(255,255,255,0.06)', color: 'var(--text-secondary)' }}>
                      {label.file_type || '—'}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-sm" style={{ color: 'var(--text-secondary)' }}>
                    {label.file_size ? `${(label.file_size / 1024).toFixed(0)}KB` : '—'}
                  </td>
                  <td className="px-5 py-4">
                    <span className={STATUS_STYLES[label.status] || 'status-warning'}>
                      {label.status === 'processing' ? (
                        <><Loader2 size={12} className="animate-spin" /> Processing</>
                      ) : label.status}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-sm" style={{ color: 'var(--text-secondary)' }}>
                    <div className="flex items-center gap-1.5">
                      <Clock size={13} />
                      {label.created_at ? new Date(label.created_at).toLocaleDateString() : '—'}
                    </div>
                  </td>
                  <td className="px-5 py-4">
                    <div className="flex items-center gap-1" onClick={e => e.stopPropagation()}>
                      <button onClick={() => navigate(`/results/${label.id}`)}
                        className="w-8 h-8 rounded-lg flex items-center justify-center transition-all"
                        style={{ color: 'var(--text-muted)' }}
                        title="View Results"
                        onMouseOver={(e) => { e.currentTarget.style.color = '#6366f1'; e.currentTarget.style.background = 'rgba(99,102,241,0.1)' }}
                        onMouseOut={(e) => { e.currentTarget.style.color = 'var(--text-muted)'; e.currentTarget.style.background = 'transparent' }}>
                        <Eye size={15} />
                      </button>
                      <button onClick={(e) => handleDownload(label.id, e)}
                        className="w-8 h-8 rounded-lg flex items-center justify-center transition-all"
                        style={{ color: 'var(--text-muted)' }}
                        title="Download PDF"
                        onMouseOver={(e) => { e.currentTarget.style.color = '#10b981'; e.currentTarget.style.background = 'rgba(16,185,129,0.1)' }}
                        onMouseOut={(e) => { e.currentTarget.style.color = 'var(--text-muted)'; e.currentTarget.style.background = 'transparent' }}>
                        <Download size={15} />
                      </button>
                      <button onClick={(e) => handleDelete(label.id, e)}
                        disabled={deleting === label.id}
                        className="w-8 h-8 rounded-lg flex items-center justify-center transition-all"
                        style={{ color: 'var(--text-muted)' }}
                        title="Delete"
                        onMouseOver={(e) => { e.currentTarget.style.color = '#ef4444'; e.currentTarget.style.background = 'rgba(239,68,68,0.1)' }}
                        onMouseOut={(e) => { e.currentTarget.style.color = 'var(--text-muted)'; e.currentTarget.style.background = 'transparent' }}>
                        {deleting === label.id
                          ? <Loader2 size={15} className="animate-spin" />
                          : <Trash2 size={15} />}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
