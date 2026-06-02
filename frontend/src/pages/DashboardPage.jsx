import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell
} from 'recharts'
import {
  FileCheck, XCircle, AlertTriangle, BarChart2, Upload,
  TrendingUp, Clock, ChevronRight, RefreshCw
} from 'lucide-react'
import { dashboardAPI } from '../services/api'
import useAuthStore from '../store/authStore'
import toast from 'react-hot-toast'

function StatCard({ title, value, subtitle, icon: Icon, color, glow }) {
  return (
    <div className="glass-card p-6 flex items-center gap-4"
      style={{ borderColor: `${color}22` }}>
      <div className="w-14 h-14 rounded-xl flex items-center justify-center flex-shrink-0"
        style={{ background: `${color}18`, boxShadow: `0 0 20px ${color}22` }}>
        <Icon size={24} style={{ color }} />
      </div>
      <div>
        <p className="text-2xl font-bold font-display" style={{ color }}>
          {value ?? '—'}
        </p>
        <p className="text-sm font-semibold text-white">{title}</p>
        {subtitle && <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>{subtitle}</p>}
      </div>
    </div>
  )
}

const STATUS_COLORS = {
  PASS: '#10b981',
  FAIL: '#ef4444',
  WARNING: '#f59e0b',
}

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const { user } = useAuthStore()
  const navigate = useNavigate()

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await dashboardAPI.stats()
      setStats(data)
    } catch {
      toast.error('Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const scoreDistData = stats ? [
    { range: '0–25%', count: stats.score_distribution['0-25'], color: '#ef4444' },
    { range: '26–50%', count: stats.score_distribution['26-50'], color: '#f97316' },
    { range: '51–75%', count: stats.score_distribution['51-75'], color: '#f59e0b' },
    { range: '76–100%', count: stats.score_distribution['76-100'], color: '#10b981' },
  ] : []

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-display font-bold text-white">
            Good {new Date().getHours() < 12 ? 'morning' : 'evening'}, {user?.full_name?.split(' ')[0] || user?.username} 👋
          </h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
            Sri Lankan Food Label Compliance Dashboard
          </p>
        </div>
        <div className="flex gap-3">
          <button onClick={load} className="btn-secondary">
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            Refresh
          </button>
          <button onClick={() => navigate('/upload')} className="btn-primary">
            <Upload size={16} />
            New Upload
          </button>
        </div>
      </div>

      {/* Stat Cards */}
      {loading ? (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="glass-card p-6 h-24 shimmer" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            title="Total Labels" value={stats?.total_labels}
            subtitle="All time uploads"
            icon={BarChart2} color="#6366f1"
          />
          <StatCard
            title="Passed" value={stats?.passed}
            subtitle="Fully compliant"
            icon={FileCheck} color="#10b981"
          />
          <StatCard
            title="Failed" value={stats?.failed}
            subtitle="Need revision"
            icon={XCircle} color="#ef4444"
          />
          <StatCard
            title="Avg. Score" value={stats ? `${stats.avg_compliance_score}%` : null}
            subtitle="Compliance rate"
            icon={TrendingUp} color="#f59e0b"
          />
        </div>
      )}

      {/* Charts + Recent */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Score Distribution Chart */}
        <div className="glass-card p-6 lg:col-span-2">
          <h3 className="font-display font-bold text-white mb-6">Score Distribution</h3>
          {loading ? (
            <div className="h-48 shimmer rounded-xl" />
          ) : scoreDistData.every(d => d.count === 0) ? (
            <div className="h-48 flex items-center justify-center">
              <p style={{ color: 'var(--text-muted)' }} className="text-sm">No data yet</p>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={180}>
              <BarChart data={scoreDistData} barCategoryGap="30%">
                <XAxis dataKey="range" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    background: 'rgba(17,25,40,0.95)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '10px',
                    color: '#f1f5f9',
                  }}
                />
                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                  {scoreDistData.map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Recent Labels */}
        <div className="glass-card p-6 lg:col-span-3">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-display font-bold text-white">Recent Labels</h3>
            <button onClick={() => navigate('/history')}
              className="text-xs flex items-center gap-1 transition-colors"
              style={{ color: '#6366f1' }}>
              View All <ChevronRight size={14} />
            </button>
          </div>

          {loading ? (
            <div className="space-y-3">
              {[...Array(4)].map((_, i) => <div key={i} className="h-12 shimmer rounded-xl" />)}
            </div>
          ) : !stats?.recent_labels?.length ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <Upload size={40} style={{ color: 'var(--text-muted)' }} className="mb-3" />
              <p className="text-white font-medium">No labels uploaded yet</p>
              <p className="text-sm mt-1" style={{ color: 'var(--text-muted)' }}>
                Upload your first food label to get started
              </p>
              <button onClick={() => navigate('/upload')} className="btn-primary mt-4 text-sm">
                Upload Label
              </button>
            </div>
          ) : (
            <div className="space-y-2">
              {stats.recent_labels.map((label) => (
                <button
                  key={label.id}
                  onClick={() => navigate(`/results/${label.id}`)}
                  className="w-full flex items-center gap-4 p-3 rounded-xl transition-all duration-200 text-left"
                  style={{ background: 'rgba(255,255,255,0.02)' }}
                  onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.05)'}
                  onMouseOut={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.02)'}
                >
                  <div className="w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0"
                    style={{ background: 'rgba(99,102,241,0.15)' }}>
                    <Clock size={16} className="text-indigo-400" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-white truncate">
                      {label.filename}
                    </p>
                    <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                      {label.created_at ? new Date(label.created_at).toLocaleDateString() : '—'}
                    </p>
                  </div>
                  <div className="flex items-center gap-3 flex-shrink-0">
                    {label.score !== null && (
                      <span className="text-sm font-bold"
                        style={{ color: STATUS_COLORS[label.status] || 'var(--text-secondary)' }}>
                        {label.score?.toFixed(0)}%
                      </span>
                    )}
                    <span className={
                      label.status === 'PASS' ? 'status-pass' :
                      label.status === 'FAIL' ? 'status-fail' :
                      label.status === 'WARNING' ? 'status-warning' : 'status-warning'
                    }>
                      {label.status || 'Processing'}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Compliance Overview Bar */}
      {stats && stats.total_labels > 0 && (
        <div className="glass-card p-6">
          <h3 className="font-display font-bold text-white mb-4">Compliance Overview</h3>
          <div className="flex gap-1 h-4 rounded-full overflow-hidden mb-4">
            {stats.passed > 0 && (
              <div className="h-full rounded-l-full transition-all duration-1000"
                style={{ width: `${(stats.passed / stats.total_labels) * 100}%`, background: '#10b981' }} />
            )}
            {stats.warnings > 0 && (
              <div className="h-full transition-all duration-1000"
                style={{ width: `${(stats.warnings / stats.total_labels) * 100}%`, background: '#f59e0b' }} />
            )}
            {stats.failed > 0 && (
              <div className="h-full rounded-r-full transition-all duration-1000"
                style={{ width: `${(stats.failed / stats.total_labels) * 100}%`, background: '#ef4444' }} />
            )}
          </div>
          <div className="flex gap-6 text-sm">
            {[
              { label: 'Pass', value: stats.passed, color: '#10b981' },
              { label: 'Warning', value: stats.warnings, color: '#f59e0b' },
              { label: 'Fail', value: stats.failed, color: '#ef4444' },
            ].map(({ label, value, color }) => (
              <div key={label} className="flex items-center gap-2">
                <div className="w-2.5 h-2.5 rounded-full" style={{ background: color }} />
                <span style={{ color: 'var(--text-secondary)' }}>{label}:</span>
                <span className="font-semibold text-white">{value}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
