import React, { useEffect, useState } from 'react'
import {
  Plus, Pencil, Trash2, Save, X, Shield, Users,
  ToggleLeft, ToggleRight, Loader2, RefreshCw, Settings
} from 'lucide-react'
import toast from 'react-hot-toast'
import { adminAPI } from '../services/api'
import useAuthStore from '../store/authStore'

const SEVERITY_COLORS = {
  error: { color: '#ef4444', bg: 'rgba(239,68,68,0.12)', border: 'rgba(239,68,68,0.25)' },
  warning: { color: '#f59e0b', bg: 'rgba(245,158,11,0.12)', border: 'rgba(245,158,11,0.25)' },
  info: { color: '#6366f1', bg: 'rgba(99,102,241,0.12)', border: 'rgba(99,102,241,0.25)' },
}

const EMPTY_RULE = {
  rule_key: '', rule_name: '', description: '',
  category: 'mandatory', severity: 'error', regulation_ref: '', sort_order: 0,
}

export default function AdminPage() {
  const [rules, setRules] = useState([])
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState('rules')
  const [showForm, setShowForm] = useState(false)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState(EMPTY_RULE)
  const [saving, setSaving] = useState(false)
  const { user } = useAuthStore()
  const isAdmin = user?.role === 'admin' || user?.role === 'superadmin'

  const load = async () => {
    setLoading(true)
    try {
      const [rulesRes, usersRes] = await Promise.all([
        adminAPI.listRules(),
        isAdmin ? adminAPI.listUsers() : Promise.resolve({ data: [] }),
      ])
      setRules(rulesRes.data)
      setUsers(usersRes.data)
    } catch {
      toast.error('Failed to load admin data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const openCreate = () => {
    setEditId(null)
    setForm(EMPTY_RULE)
    setShowForm(true)
  }

  const openEdit = (rule) => {
    setEditId(rule.id)
    setForm({
      rule_key: rule.rule_key, rule_name: rule.rule_name,
      description: rule.description || '', category: rule.category,
      severity: rule.severity, regulation_ref: rule.regulation_ref || '',
      sort_order: rule.sort_order,
    })
    setShowForm(true)
  }

  const handleSave = async () => {
    if (!form.rule_key || !form.rule_name) {
      toast.error('Rule key and name are required')
      return
    }
    setSaving(true)
    try {
      if (editId) {
        await adminAPI.updateRule(editId, form)
        toast.success('Rule updated')
      } else {
        await adminAPI.createRule(form)
        toast.success('Rule created')
      }
      setShowForm(false)
      load()
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to save rule')
    } finally {
      setSaving(false)
    }
  }

  const handleToggle = async (rule) => {
    try {
      await adminAPI.updateRule(rule.id, { is_active: !rule.is_active })
      setRules(prev => prev.map(r => r.id === rule.id ? { ...r, is_active: !r.is_active } : r))
    } catch {
      toast.error('Failed to toggle rule')
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Delete this rule permanently?')) return
    try {
      await adminAPI.deleteRule(id)
      setRules(prev => prev.filter(r => r.id !== id))
      toast.success('Rule deleted')
    } catch {
      toast.error('Failed to delete rule')
    }
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-display font-bold text-white flex items-center gap-3">
            <Settings size={28} className="text-indigo-400" />
            Admin Panel
          </h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
            Manage compliance checklist rules and user accounts
          </p>
        </div>
        <button onClick={load} className="btn-secondary">
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
        </button>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 p-1 rounded-xl w-fit"
        style={{ background: 'rgba(255,255,255,0.04)' }}>
        {[
          { key: 'rules', label: 'Checklist Rules', icon: Shield },
          { key: 'users', label: 'Users', icon: Users },
        ].map(({ key, label, icon: Icon }) => (
          <button key={key} onClick={() => setTab(key)}
            className="flex items-center gap-2 px-5 py-2 rounded-lg text-sm font-medium transition-all duration-200"
            style={{
              background: tab === key ? 'rgba(99,102,241,0.25)' : 'transparent',
              color: tab === key ? 'white' : 'var(--text-muted)',
              border: tab === key ? '1px solid rgba(99,102,241,0.35)' : '1px solid transparent',
            }}>
            <Icon size={15} />
            {label}
          </button>
        ))}
      </div>

      {/* Rules Tab */}
      {tab === 'rules' && (
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
              {rules.filter(r => r.is_active).length} active · {rules.length} total rules
            </p>
            {isAdmin && (
              <button onClick={openCreate} className="btn-primary">
                <Plus size={16} /> Add Rule
              </button>
            )}
          </div>

          {/* Add/Edit Form */}
          {showForm && (
            <div className="glass-card p-6 border-2 animate-fade-in"
              style={{ borderColor: 'rgba(99,102,241,0.3)' }}>
              <div className="flex items-center justify-between mb-5">
                <h3 className="font-display font-bold text-white">
                  {editId ? 'Edit Rule' : 'New Compliance Rule'}
                </h3>
                <button onClick={() => setShowForm(false)}
                  className="w-8 h-8 rounded-lg flex items-center justify-center transition-colors"
                  style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--text-muted)' }}
                  onMouseOver={e => e.currentTarget.style.color = 'white'}
                  onMouseOut={e => e.currentTarget.style.color = 'var(--text-muted)'}>
                  <X size={16} />
                </button>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Rule Key *
                  </label>
                  <input value={form.rule_key} onChange={e => setForm({ ...form, rule_key: e.target.value })}
                    placeholder="e.g. product_name" className="input-field"
                    disabled={!!editId} />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Rule Name *
                  </label>
                  <input value={form.rule_name} onChange={e => setForm({ ...form, rule_name: e.target.value })}
                    placeholder="e.g. Product Name" className="input-field" />
                </div>
                <div className="col-span-2">
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Description
                  </label>
                  <input value={form.description} onChange={e => setForm({ ...form, description: e.target.value })}
                    placeholder="Rule description..." className="input-field" />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Category
                  </label>
                  <select value={form.category} onChange={e => setForm({ ...form, category: e.target.value })}
                    className="input-field">
                    <option value="mandatory">Mandatory</option>
                    <option value="recommended">Recommended</option>
                    <option value="optional">Optional</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Severity
                  </label>
                  <select value={form.severity} onChange={e => setForm({ ...form, severity: e.target.value })}
                    className="input-field">
                    <option value="error">Error (FAIL)</option>
                    <option value="warning">Warning</option>
                    <option value="info">Info</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Regulation Reference
                  </label>
                  <input value={form.regulation_ref} onChange={e => setForm({ ...form, regulation_ref: e.target.value })}
                    placeholder="e.g. SLS 1: Section 3.1" className="input-field" />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
                    Sort Order
                  </label>
                  <input type="number" value={form.sort_order}
                    onChange={e => setForm({ ...form, sort_order: parseInt(e.target.value) || 0 })}
                    className="input-field" />
                </div>
              </div>
              <div className="flex gap-3 mt-5">
                <button onClick={handleSave} disabled={saving} className="btn-primary">
                  {saving ? <Loader2 size={16} className="animate-spin" /> : <Save size={16} />}
                  {saving ? 'Saving...' : 'Save Rule'}
                </button>
                <button onClick={() => setShowForm(false)} className="btn-secondary">
                  Cancel
                </button>
              </div>
            </div>
          )}

          {/* Rules List */}
          {loading ? (
            <div className="glass-card p-8 flex items-center justify-center">
              <Loader2 size={28} className="animate-spin text-indigo-400" />
            </div>
          ) : (
            <div className="glass-card overflow-hidden">
              <table className="w-full">
                <thead>
                  <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                    {['Rule', 'Category', 'Severity', 'Regulation', 'Status', 'Actions'].map(h => (
                      <th key={h} className="px-5 py-4 text-left text-xs font-semibold uppercase tracking-wider"
                        style={{ color: 'var(--text-muted)' }}>
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {rules.map((rule, i) => {
                    const sc = SEVERITY_COLORS[rule.severity] || SEVERITY_COLORS.info
                    return (
                      <tr key={rule.id}
                        style={{ borderBottom: i < rules.length - 1 ? '1px solid rgba(255,255,255,0.04)' : 'none' }}
                        onMouseOver={e => e.currentTarget.style.background = 'rgba(255,255,255,0.02)'}
                        onMouseOut={e => e.currentTarget.style.background = 'transparent'}>
                        <td className="px-5 py-4">
                          <p className="text-sm font-semibold text-white">{rule.rule_name}</p>
                          <p className="text-xs font-mono mt-0.5" style={{ color: 'var(--text-muted)' }}>
                            {rule.rule_key}
                          </p>
                        </td>
                        <td className="px-5 py-4">
                          <span className="text-xs px-2.5 py-1 rounded-full font-medium capitalize"
                            style={{
                              background: 'rgba(99,102,241,0.12)',
                              color: '#a5b4fc',
                              border: '1px solid rgba(99,102,241,0.2)',
                            }}>
                            {rule.category}
                          </span>
                        </td>
                        <td className="px-5 py-4">
                          <span className="text-xs px-2.5 py-1 rounded-full font-medium capitalize"
                            style={{ background: sc.bg, color: sc.color, border: `1px solid ${sc.border}` }}>
                            {rule.severity}
                          </span>
                        </td>
                        <td className="px-5 py-4 text-xs max-w-36 truncate"
                          style={{ color: 'var(--text-muted)' }}>
                          {rule.regulation_ref || '—'}
                        </td>
                        <td className="px-5 py-4">
                          {isAdmin ? (
                            <button onClick={() => handleToggle(rule)}
                              className="flex items-center gap-1.5 text-xs font-medium transition-colors">
                              {rule.is_active
                                ? <><ToggleRight size={20} className="text-emerald-400" /><span className="text-emerald-400">Active</span></>
                                : <><ToggleLeft size={20} style={{ color: 'var(--text-muted)' }} /><span style={{ color: 'var(--text-muted)' }}>Inactive</span></>
                              }
                            </button>
                          ) : (
                            <span className={rule.is_active ? 'status-pass' : 'status-fail'}>
                              {rule.is_active ? 'Active' : 'Inactive'}
                            </span>
                          )}
                        </td>
                        <td className="px-5 py-4">
                          {isAdmin && (
                            <div className="flex items-center gap-1">
                              <button onClick={() => openEdit(rule)}
                                className="w-8 h-8 rounded-lg flex items-center justify-center transition-all"
                                style={{ color: 'var(--text-muted)' }}
                                onMouseOver={e => { e.currentTarget.style.color = '#6366f1'; e.currentTarget.style.background = 'rgba(99,102,241,0.1)' }}
                                onMouseOut={e => { e.currentTarget.style.color = 'var(--text-muted)'; e.currentTarget.style.background = 'transparent' }}>
                                <Pencil size={14} />
                              </button>
                              <button onClick={() => handleDelete(rule.id)}
                                className="w-8 h-8 rounded-lg flex items-center justify-center transition-all"
                                style={{ color: 'var(--text-muted)' }}
                                onMouseOver={e => { e.currentTarget.style.color = '#ef4444'; e.currentTarget.style.background = 'rgba(239,68,68,0.1)' }}
                                onMouseOut={e => { e.currentTarget.style.color = 'var(--text-muted)'; e.currentTarget.style.background = 'transparent' }}>
                                <Trash2 size={14} />
                              </button>
                            </div>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Users Tab */}
      {tab === 'users' && (
        <div className="glass-card overflow-hidden">
          {loading ? (
            <div className="flex items-center justify-center h-48">
              <Loader2 size={28} className="animate-spin text-indigo-400" />
            </div>
          ) : (
            <table className="w-full">
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                  {['User', 'Email', 'Company', 'Role', 'Status', 'Joined'].map(h => (
                    <th key={h} className="px-5 py-4 text-left text-xs font-semibold uppercase tracking-wider"
                      style={{ color: 'var(--text-muted)' }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {users.map((u, i) => (
                  <tr key={u.id}
                    style={{ borderBottom: i < users.length - 1 ? '1px solid rgba(255,255,255,0.04)' : 'none' }}
                    onMouseOver={e => e.currentTarget.style.background = 'rgba(255,255,255,0.02)'}
                    onMouseOut={e => e.currentTarget.style.background = 'transparent'}>
                    <td className="px-5 py-4">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold"
                          style={{ background: 'linear-gradient(135deg, #6366f1, #8b5cf6)' }}>
                          {u.full_name?.[0] || u.username?.[0] || 'U'}
                        </div>
                        <span className="text-sm font-medium text-white">
                          {u.full_name || u.username}
                        </span>
                      </div>
                    </td>
                    <td className="px-5 py-4 text-sm" style={{ color: 'var(--text-secondary)' }}>{u.email}</td>
                    <td className="px-5 py-4 text-sm" style={{ color: 'var(--text-secondary)' }}>
                      {u.company || '—'}
                    </td>
                    <td className="px-5 py-4">
                      <span className="text-xs px-2.5 py-1 rounded-full font-medium capitalize"
                        style={{
                          background: u.role === 'admin' ? 'rgba(245,158,11,0.12)' : 'rgba(99,102,241,0.12)',
                          color: u.role === 'admin' ? '#f59e0b' : '#a5b4fc',
                          border: `1px solid ${u.role === 'admin' ? 'rgba(245,158,11,0.25)' : 'rgba(99,102,241,0.2)'}`,
                        }}>
                        {u.role}
                      </span>
                    </td>
                    <td className="px-5 py-4">
                      <span className={u.is_active ? 'status-pass' : 'status-fail'}>
                        {u.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-sm" style={{ color: 'var(--text-secondary)' }}>
                      {u.created_at ? new Date(u.created_at).toLocaleDateString() : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  )
}
