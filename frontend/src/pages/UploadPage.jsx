import React, { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import {
  Upload, FileImage, FileText, X, Loader2, CheckCircle2,
  AlertCircle, Sparkles, Eye
} from 'lucide-react'
import toast from 'react-hot-toast'
import { labelsAPI } from '../services/api'

const FORMATS = ['JPG', 'PNG', 'WEBP', 'PDF']

const STAGES = [
  { key: 'upload', label: 'Uploading file...' },
  { key: 'ocr', label: 'Running OCR extraction...' },
  { key: 'validation', label: 'Validating compliance...' },
  { key: 'ai', label: 'Generating AI analysis...' },
  { key: 'report', label: 'Creating PDF report...' },
]

export default function UploadPage() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [stage, setStage] = useState(0)
  const [progress, setProgress] = useState(0)
  const navigate = useNavigate()

  const onDrop = useCallback((accepted, rejected) => {
    if (rejected.length > 0) {
      toast.error('File type not supported. Use JPG, PNG, or PDF.')
      return
    }
    const f = accepted[0]
    setFile(f)
    if (f.type !== 'application/pdf') {
      setPreview(URL.createObjectURL(f))
    } else {
      setPreview(null)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
      'image/webp': ['.webp'],
      'application/pdf': ['.pdf'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  const removeFile = (e) => {
    e.stopPropagation()
    setFile(null)
    setPreview(null)
  }

  const handleUpload = async () => {
    if (!file) { toast.error('Please select a file first'); return }
    setLoading(true)
    setStage(0)
    setProgress(0)

    // Simulate stage progression
    const stageTimer = setInterval(() => {
      setStage(prev => {
        if (prev < STAGES.length - 1) return prev + 1
        clearInterval(stageTimer)
        return prev
      })
    }, 2500)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const { data } = await labelsAPI.upload(formData, (e) => {
        if (e.total) setProgress(Math.round((e.loaded / e.total) * 100))
      })
      clearInterval(stageTimer)
      toast.success('Label analyzed successfully!')
      navigate(`/results/${data.label.id}`)
    } catch (err) {
      clearInterval(stageTimer)
      toast.error(err.response?.data?.detail || 'Upload failed. Please try again.')
    } finally {
      setLoading(false)
      setStage(0)
    }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-display font-bold text-white">Upload Label</h1>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
          Upload a food label image or PDF for AI-powered compliance analysis
        </p>
      </div>

      {/* Drop Zone */}
      <div
        {...getRootProps()}
        className={`dropzone glass-card p-12 text-center cursor-pointer transition-all duration-300 ${isDragActive ? 'active' : ''}`}
        style={{
          border: file ? '2px solid rgba(99,102,241,0.5)' : undefined,
          background: isDragActive ? 'rgba(99,102,241,0.07)' : undefined,
        }}
      >
        <input {...getInputProps()} />

        {!file ? (
          <div className="space-y-4">
            <div className="w-20 h-20 mx-auto rounded-2xl flex items-center justify-center"
              style={{ background: 'rgba(99,102,241,0.12)', border: '2px dashed rgba(99,102,241,0.3)' }}>
              <Upload size={36} className="text-indigo-400" />
            </div>
            <div>
              <p className="text-lg font-semibold text-white">
                {isDragActive ? 'Drop it here!' : 'Drag & drop your label'}
              </p>
              <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
                or <span className="text-indigo-400 font-medium">click to browse</span>
              </p>
            </div>
            <div className="flex items-center justify-center gap-2 flex-wrap">
              {FORMATS.map((fmt) => (
                <span key={fmt} className="px-2.5 py-1 rounded-lg text-xs font-medium"
                  style={{
                    background: 'rgba(255,255,255,0.05)',
                    border: '1px solid rgba(255,255,255,0.08)',
                    color: 'var(--text-secondary)',
                  }}>
                  {fmt}
                </span>
              ))}
              <span className="text-xs" style={{ color: 'var(--text-muted)' }}>· Max 10MB</span>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {preview ? (
              <div className="relative inline-block">
                <img src={preview} alt="Preview" className="max-h-48 max-w-full mx-auto rounded-xl object-contain" />
              </div>
            ) : (
              <div className="w-20 h-20 mx-auto rounded-2xl flex items-center justify-center"
                style={{ background: 'rgba(99,102,241,0.15)' }}>
                <FileText size={40} className="text-indigo-400" />
              </div>
            )}
            <div className="flex items-center justify-center gap-3">
              <div className="flex items-center gap-2 px-4 py-2 rounded-xl"
                style={{ background: 'rgba(16,185,129,0.12)', border: '1px solid rgba(16,185,129,0.2)' }}>
                <CheckCircle2 size={16} className="text-emerald-400" />
                <span className="text-sm text-emerald-300 font-medium">{file.name}</span>
                <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
                  ({(file.size / 1024).toFixed(0)}KB)
                </span>
              </div>
              <button onClick={removeFile}
                className="w-8 h-8 rounded-lg flex items-center justify-center transition-colors"
                style={{ background: 'rgba(239,68,68,0.1)', color: '#ef4444' }}
                onMouseOver={(e) => e.currentTarget.style.background = 'rgba(239,68,68,0.2)'}
                onMouseOut={(e) => e.currentTarget.style.background = 'rgba(239,68,68,0.1)'}>
                <X size={16} />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Processing Progress */}
      {loading && (
        <div className="glass-card p-6 space-y-4 animate-fade-in">
          <div className="flex items-center gap-3">
            <Loader2 size={20} className="text-indigo-400 animate-spin flex-shrink-0" />
            <div>
              <p className="font-semibold text-white text-sm">{STAGES[stage]?.label}</p>
              <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
                Please wait — this may take 30–60 seconds
              </p>
            </div>
          </div>

          {/* Stage Progress */}
          <div className="space-y-2">
            {STAGES.map((s, i) => (
              <div key={s.key} className="flex items-center gap-3">
                <div className={`w-5 h-5 rounded-full flex items-center justify-center flex-shrink-0 transition-all duration-500 ${
                  i < stage ? 'bg-emerald-500' : i === stage ? 'bg-indigo-500' : ''
                }`} style={i > stage ? { background: 'rgba(255,255,255,0.08)' } : {}}>
                  {i < stage ? (
                    <CheckCircle2 size={12} className="text-white" />
                  ) : i === stage ? (
                    <Loader2 size={10} className="text-white animate-spin" />
                  ) : (
                    <span className="w-1.5 h-1.5 rounded-full block"
                      style={{ background: 'rgba(255,255,255,0.2)' }} />
                  )}
                </div>
                <span className="text-xs transition-colors"
                  style={{ color: i <= stage ? 'var(--text-primary)' : 'var(--text-muted)' }}>
                  {s.label}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Action Button */}
      {!loading && (
        <button
          onClick={handleUpload}
          disabled={!file}
          className="btn-primary w-full justify-center py-4 text-base"
          style={!file ? { opacity: 0.5, cursor: 'not-allowed', transform: 'none', boxShadow: 'none' } : {}}
        >
          <Sparkles size={20} />
          Analyze Label for Compliance
        </button>
      )}

      {/* Info Cards */}
      <div className="grid grid-cols-3 gap-4">
        {[
          { icon: Eye, title: 'OCR Extraction', desc: 'EasyOCR + OpenCV extract all text fields' },
          { icon: CheckCircle2, title: 'SL Regulations', desc: 'Validated against Food Labelling Reg. 2005' },
          { icon: Sparkles, title: 'AI Analysis', desc: 'Claude AI provides actionable suggestions' },
        ].map(({ icon: Icon, title, desc }) => (
          <div key={title} className="glass-card p-4 text-center">
            <div className="w-10 h-10 mx-auto rounded-xl flex items-center justify-center mb-3"
              style={{ background: 'rgba(99,102,241,0.12)' }}>
              <Icon size={18} className="text-indigo-400" />
            </div>
            <p className="text-sm font-semibold text-white">{title}</p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>{desc}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
