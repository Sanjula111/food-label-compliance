import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  CheckCircle2, XCircle, AlertTriangle, Download, ArrowLeft,
  FileText, Package, Calendar, Weight, Barcode, MapPin,
  ChefHat, Hash, Shield, Thermometer, Globe, Loader2,
  Sparkles, TrendingUp, Info
} from 'lucide-react'
import toast from 'react-hot-toast'
import { labelsAPI, reportsAPI } from '../services/api'

const STATUS_CONFIG = {
  PASS: { color: '#10b981', bg: 'rgba(16,185,129,0.12)', border: 'rgba(16,185,129,0.25)', label: 'PASS', icon: CheckCircle2 },
  FAIL: { color: '#ef4444', bg: 'rgba(239,68,68,0.12)', border: 'rgba(239,68,68,0.25)', label: 'FAIL', icon: XCircle },
  WARNING: { color: '#f59e0b', bg: 'rgba(245,158,11,0.12)', border: 'rgba(245,158,11,0.25)', label: 'WARNING', icon: AlertTriangle },
}

const FIELD_ICONS = {
  product_name: Package,
  ingredients: ChefHat,
  expiry_date: Calendar,
  manufacturing_date: Calendar,
  net_weight: Weight,
  barcode: Barcode,
  manufacturer_name: FileText,
  manufacturer_address: MapPin,
  nutrition_facts: TrendingUp,
  batch_number: Hash,
  warnings: Shield,
  storage_instructions: Thermometer,
  sinhala_text: Globe,
  tamil_text: Globe,
}

const FIELD_LABELS = {
  product_name: 'Product Name',
  ingredients: 'Ingredients',
  expiry_date: 'Expiry Date',
  manufacturing_date: 'Mfg. Date',
  net_weight: 'Net Weight',
  barcode: 'Barcode',
  manufacturer_name: 'Manufacturer',
  manufacturer_address: 'Address',
  nutrition_facts: 'Nutrition Facts',
  batch_number: 'Batch No.',
  warnings: 'Warnings',
  storage_instructions: 'Storage',
  sinhala_text: 'Sinhala',
  tamil_text: 'Tamil',
}

function ScoreRing({ score, status }) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.WARNING
  const circumference = 2 * Math.PI * 54
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="relative w-36 h-36 flex items-center justify-center">
      <svg className="absolute inset-0 -rotate-90" viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="54" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="10" />
        <circle
          cx="60" cy="60" r="54" fill="none"
          stroke={cfg.color} strokeWidth="10"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 1.5s ease-out', filter: `drop-shadow(0 0 8px ${cfg.color}66)` }}
        />
      </svg>
      <div className="text-center z-10">
        <p className="text-3xl font-display font-bold" style={{ color: cfg.color }}>
          {score?.toFixed(0)}%
        </p>
        <p className="text-xs font-semibold mt-0.5" style={{ color: cfg.color }}>{cfg.label}</p>
      </div>
    </div>
  )
}

function ChecklistItem({ item }) {
  const st = item.status === 'pass' ? 'PASS' : item.status === 'warning' ? 'WARNING' : 'FAIL'
  const cfg = STATUS_CONFIG[st]
  const Icon = cfg.icon

  return (
    <div className="flex items-start gap-3 p-3 rounded-xl transition-all duration-200"
      style={{ background: 'rgba(255,255,255,0.02)' }}
      onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.04)'}
      onMouseOut={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.02)'}
    >
      <div className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 mt-0.5"
        style={{ background: cfg.bg }}>
        <Icon size={16} style={{ color: cfg.color }} />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-sm font-semibold text-white">{item.rule_name}</span>
          <span className="text-xs px-2 py-0.5 rounded-full font-medium"
            style={{ background: cfg.bg, color: cfg.color, border: `1px solid ${cfg.border}` }}>
            {st}
          </span>
          {item.category && (
            <span className="text-xs px-2 py-0.5 rounded-full"
              style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--text-muted)' }}>
              {item.category}
            </span>
          )}
        </div>
        {(item.found_value || item.message) && (
          <p className="text-xs mt-1 truncate" style={{ color: 'var(--text-secondary)' }}>
            {item.found_value || item.message}
          </p>
        )}
        {item.regulation_ref && (
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            📋 {item.regulation_ref}
          </p>
        )}
      </div>
    </div>
  )
}

export default function ResultsPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [downloading, setDownloading] = useState(false)
  const [activeTab, setActiveTab] = useState('checklist')

  useEffect(() => {
    labelsAPI.get(id)
      .then(res => setData(res.data))
      .catch(() => toast.error('Failed to load results'))
      .finally(() => setLoading(false))
  }, [id])

  const downloadReport = async () => {
    setDownloading(true)
    try {
      const res = await reportsAPI.download(id)
      const url = URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const a = document.createElement('a')
      a.href = url
      a.download = `compliance_report_${id}.pdf`
      a.click()
      URL.revokeObjectURL(url)
      toast.success('Report downloaded!')
    } catch {
      toast.error('Failed to download report')
    } finally {
      setDownloading(false)
    }
  }

  if (loading) return (
    <div className="flex items-center justify-center h-96">
      <div className="text-center space-y-4">
        <Loader2 size={40} className="animate-spin text-indigo-400 mx-auto" />
        <p style={{ color: 'var(--text-secondary)' }}>Loading compliance results...</p>
      </div>
    </div>
  )

  if (!data) return (
    <div className="text-center py-24">
      <XCircle size={48} className="mx-auto mb-4 text-red-400" />
      <p className="text-white font-semibold">Results not found</p>
      <button onClick={() => navigate('/history')} className="btn-primary mt-4">Back to History</button>
    </div>
  )

  const { label, ocr, compliance } = data
  const fields = ocr?.extracted_fields || {}
  const checklist = compliance?.checklist_results || []
  const passed = checklist.filter(r => r.status === 'pass').length
  const failed = checklist.filter(r => r.status === 'fail').length
  const warned = checklist.filter(r => r.status === 'warning').length

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center gap-4">
        <button onClick={() => navigate(-1)}
          className="w-10 h-10 rounded-xl flex items-center justify-center transition-all"
          style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.08)' }}
          onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.09)'}
          onMouseOut={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.05)'}>
          <ArrowLeft size={18} className="text-white" />
        </button>
        <div className="flex-1">
          <h1 className="text-2xl font-display font-bold text-white">Compliance Results</h1>
          <p className="text-sm mt-0.5" style={{ color: 'var(--text-secondary)' }}>
            {label.original_filename} · {label.created_at ? new Date(label.created_at).toLocaleString() : ''}
          </p>
        </div>
        <button onClick={downloadReport} disabled={downloading} className="btn-primary">
          {downloading ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
          {downloading ? 'Generating...' : 'Download PDF'}
        </button>
      </div>

      {/* Score + Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Score Ring */}
        <div className="glass-card p-6 flex flex-col items-center justify-center gap-4"
          style={{
            borderColor: STATUS_CONFIG[compliance?.overall_status]?.border || 'rgba(255,255,255,0.08)',
            boxShadow: `0 0 40px ${STATUS_CONFIG[compliance?.overall_status]?.color || '#6366f1'}18`,
          }}>
          <ScoreRing
            score={compliance?.compliance_score || 0}
            status={compliance?.overall_status || 'FAIL'}
          />
          <div className="text-center">
            <p className="text-sm font-medium text-white">Compliance Score</p>
            <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
              {compliance?.compliance_score >= 80 ? 'Market Ready' :
               compliance?.compliance_score >= 60 ? 'Needs Improvement' :
               'Critical Issues Found'}
            </p>
          </div>
        </div>

        {/* Quick Stats */}
        <div className="glass-card p-6 space-y-4 md:col-span-2">
          <h3 className="font-display font-bold text-white">Validation Summary</h3>
          <div className="grid grid-cols-3 gap-3">
            {[
              { label: 'Passed', value: passed, color: '#10b981', bg: 'rgba(16,185,129,0.12)' },
              { label: 'Warnings', value: warned, color: '#f59e0b', bg: 'rgba(245,158,11,0.12)' },
              { label: 'Failed', value: failed, color: '#ef4444', bg: 'rgba(239,68,68,0.12)' },
            ].map(({ label, value, color, bg }) => (
              <div key={label} className="rounded-xl p-3 text-center" style={{ background: bg }}>
                <p className="text-2xl font-bold font-display" style={{ color }}>{value}</p>
                <p className="text-xs font-medium mt-0.5" style={{ color }}>{label}</p>
              </div>
            ))}
          </div>

          {/* Progress bars */}
          <div className="space-y-2">
            {[
              { label: 'Pass Rate', value: passed, total: checklist.length, color: '#10b981' },
              { label: 'Score', value: compliance?.compliance_score || 0, total: 100, color: STATUS_CONFIG[compliance?.overall_status]?.color || '#6366f1' },
            ].map(({ label, value, total, color }) => (
              <div key={label}>
                <div className="flex justify-between text-xs mb-1">
                  <span style={{ color: 'var(--text-secondary)' }}>{label}</span>
                  <span style={{ color }} className="font-semibold">
                    {label === 'Pass Rate' ? `${value}/${total}` : `${value?.toFixed(0)}%`}
                  </span>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill"
                    style={{ width: `${(value / total) * 100}%`, background: color }} />
                </div>
              </div>
            ))}
          </div>

          {ocr && (
            <div className="flex gap-4 text-xs pt-2 border-t" style={{ borderColor: 'rgba(255,255,255,0.06)' }}>
              <span style={{ color: 'var(--text-muted)' }}>
                OCR Engine: <span className="text-white font-medium">{ocr.ocr_engine}</span>
              </span>
              <span style={{ color: 'var(--text-muted)' }}>
                Confidence: <span className="text-white font-medium">{(ocr.confidence_score * 100).toFixed(0)}%</span>
              </span>
              <span style={{ color: 'var(--text-muted)' }}>
                Time: <span className="text-white font-medium">{ocr.processing_time}s</span>
              </span>
              {ocr.languages_detected?.length > 0 && (
                <span style={{ color: 'var(--text-muted)' }}>
                  Languages: <span className="text-white font-medium">{ocr.languages_detected.join(', ')}</span>
                </span>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 p-1 rounded-xl w-fit"
        style={{ background: 'rgba(255,255,255,0.04)' }}>
        {[
          { key: 'checklist', label: 'Checklist' },
          { key: 'extracted', label: 'Extracted Data' },
          { key: 'suggestions', label: 'Suggestions' },
          { key: 'ai', label: 'AI Analysis' },
        ].map(({ key, label }) => (
          <button key={key} onClick={() => setActiveTab(key)}
            className="px-5 py-2 rounded-lg text-sm font-medium transition-all duration-200"
            style={{
              background: activeTab === key ? 'rgba(99,102,241,0.25)' : 'transparent',
              color: activeTab === key ? 'white' : 'var(--text-muted)',
              border: activeTab === key ? '1px solid rgba(99,102,241,0.35)' : '1px solid transparent',
            }}>
            {label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === 'checklist' && (
        <div className="glass-card p-6">
          <h3 className="font-display font-bold text-white mb-4">
            Compliance Checklist ({checklist.length} rules)
          </h3>
          <div className="space-y-1">
            {checklist.map((item, i) => (
              <ChecklistItem key={i} item={item} />
            ))}
          </div>
        </div>
      )}

      {activeTab === 'extracted' && (
        <div className="glass-card p-6">
          <h3 className="font-display font-bold text-white mb-4">Extracted Label Data</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {Object.entries(FIELD_LABELS).map(([key, label]) => {
              const Icon = FIELD_ICONS[key] || FileText
              let value = fields[key]
              if (key === 'nutrition_facts' && value && typeof value === 'object') {
                const entries = Object.entries(value).filter(([k]) => !k.startsWith('_'))
                value = entries.map(([k, v]) => `${k}: ${v}`).join(' | ')
              }
              const hasValue = value && String(value).trim()
              return (
                <div key={key} className="flex items-start gap-3 p-4 rounded-xl"
                  style={{
                    background: hasValue ? 'rgba(16,185,129,0.06)' : 'rgba(239,68,68,0.06)',
                    border: `1px solid ${hasValue ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)'}`,
                  }}>
                  <div className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0"
                    style={{ background: hasValue ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)' }}>
                    <Icon size={15} style={{ color: hasValue ? '#10b981' : '#ef4444' }} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-semibold mb-0.5" style={{ color: 'var(--text-muted)' }}>{label}</p>
                    <p className="text-sm break-words" style={{ color: hasValue ? 'var(--text-primary)' : '#ef4444' }}>
                      {hasValue ? String(value).substring(0, 120) + (String(value).length > 120 ? '...' : '') : 'Not found'}
                    </p>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {activeTab === 'suggestions' && (
        <div className="glass-card p-6">
          <h3 className="font-display font-bold text-white mb-4 flex items-center gap-2">
            <Sparkles size={18} className="text-indigo-400" />
            Recommended Actions
          </h3>
          {compliance?.suggestions?.length > 0 ? (
            <div className="space-y-3">
              {compliance.suggestions.map((sug, i) => (
                <div key={i} className="flex items-start gap-3 p-4 rounded-xl"
                  style={{ background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.15)' }}>
                  <div className="w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5 text-xs font-bold"
                    style={{ background: 'rgba(99,102,241,0.3)', color: '#a5b4fc' }}>
                    {i + 1}
                  </div>
                  <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>{sug}</p>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <CheckCircle2 size={40} className="mx-auto mb-3 text-emerald-400" />
              <p className="text-white font-semibold">No major suggestions</p>
              <p className="text-sm mt-1" style={{ color: 'var(--text-muted)' }}>
                This label meets most compliance requirements
              </p>
            </div>
          )}

          {compliance?.missing_fields?.length > 0 && (
            <div className="mt-6">
              <h4 className="font-semibold text-white mb-3 flex items-center gap-2">
                <AlertTriangle size={16} className="text-amber-400" /> Missing Fields
              </h4>
              <div className="flex flex-wrap gap-2">
                {compliance.missing_fields.map((f, i) => (
                  <span key={i} className="px-3 py-1 rounded-full text-xs font-medium"
                    style={{ background: 'rgba(239,68,68,0.12)', color: '#ef4444', border: '1px solid rgba(239,68,68,0.2)' }}>
                    {f.replace(/_/g, ' ')}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'ai' && (
        <div className="glass-card p-6">
          <h3 className="font-display font-bold text-white mb-4 flex items-center gap-2">
            <Sparkles size={18} className="text-indigo-400" />
            AI Compliance Analysis
          </h3>
          {compliance?.ai_analysis ? (
            <div className="rounded-xl p-6 text-sm leading-relaxed whitespace-pre-wrap"
              style={{
                background: 'rgba(99,102,241,0.06)',
                border: '1px solid rgba(99,102,241,0.15)',
                color: 'var(--text-secondary)',
                fontFamily: 'inherit',
              }}>
              {compliance.ai_analysis}
            </div>
          ) : (
            <div className="text-center py-8">
              <Info size={40} className="mx-auto mb-3" style={{ color: 'var(--text-muted)' }} />
              <p style={{ color: 'var(--text-muted)' }}>AI analysis not available</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
