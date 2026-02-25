import { useState, useRef } from 'react'
import {
  Mail, Upload, Link, Sparkles, Copy, Check, FileText,
  Code, ChevronDown, Loader2, AlertCircle, Tag, Zap,
} from 'lucide-react'
import toast from 'react-hot-toast'
import { generateEmailFromFiles, generateEmailFromText } from '../services/api'

const PROVIDERS = [
  { value: 'openai',     label: 'OpenAI GPT-4o' },
  { value: 'anthropic',  label: 'Anthropic Claude' },
]

const INPUT_MODES = [
  { value: 'files', label: 'URL + PDF', icon: Upload },
  { value: 'text',  label: 'Paste Text', icon: FileText },
]

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false)
  const handle = async () => {
    await navigator.clipboard.writeText(text)
    setCopied(true)
    toast.success('Copied to clipboard!')
    setTimeout(() => setCopied(false), 2000)
  }
  return (
    <button onClick={handle} className="btn-secondary text-xs px-3 py-1.5">
      {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
      {copied ? 'Copied' : 'Copy'}
    </button>
  )
}

function ResultSection({ result }) {
  const [activeTab, setActiveTab] = useState('plain')

  const tabs = [
    { id: 'plain', label: 'Plain Text', icon: FileText },
    { id: 'html',  label: 'HTML Preview', icon: Code },
  ]

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      {/* Meta chips */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="card !p-4 space-y-1">
          <p className="text-xs text-slate-500 uppercase tracking-wider">Company</p>
          <p className="font-semibold text-slate-100 text-lg">{result.company_name || '—'}</p>
        </div>
        <div className="card !p-4 space-y-1">
          <p className="text-xs text-slate-500 uppercase tracking-wider">Role</p>
          <p className="font-semibold text-slate-100 text-lg">{result.job_title || '—'}</p>
        </div>
      </div>

      {/* Keywords */}
      {result.extracted_keywords?.length > 0 && (
        <div className="card space-y-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-300">
            <Tag className="w-4 h-4 text-brand-400" />
            Extracted Keywords
          </div>
          <div className="flex flex-wrap gap-2">
            {result.extracted_keywords.map((kw) => (
              <span key={kw} className="badge bg-brand-900/40 text-brand-300 border border-brand-800/60">
                {kw}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Matched skills */}
      {result.matched_skills?.length > 0 && (
        <div className="card space-y-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-300">
            <Zap className="w-4 h-4 text-emerald-400" />
            Matched Skills
          </div>
          <div className="flex flex-wrap gap-2">
            {result.matched_skills.map((sk) => (
              <span key={sk} className="badge bg-emerald-900/30 text-emerald-300 border border-emerald-800/40">
                {sk}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Email subject */}
      {result.email?.subject && (
        <div className="card !p-4 flex items-start justify-between gap-4">
          <div>
            <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Subject Line</p>
            <p className="text-slate-100 font-medium">{result.email.subject}</p>
          </div>
          <CopyButton text={result.email.subject} />
        </div>
      )}

      {/* Email body tabs */}
      <div className="card !p-0 overflow-hidden">
        <div className="flex border-b border-slate-800">
          {tabs.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`flex items-center gap-2 px-5 py-3.5 text-sm font-medium transition-colors border-b-2 -mb-px ` +
                (activeTab === id
                  ? 'border-brand-500 text-brand-300'
                  : 'border-transparent text-slate-500 hover:text-slate-300')}
            >
              <Icon className="w-3.5 h-3.5" />
              {label}
            </button>
          ))}

          <div className="ml-auto flex items-center pr-4">
            <CopyButton text={activeTab === 'plain' ? result.email?.plain_text : result.email?.html} />
          </div>
        </div>

        <div className="p-5">
          {activeTab === 'plain' && (
            <pre className="whitespace-pre-wrap text-sm text-slate-300 leading-relaxed font-mono">
              {result.email?.plain_text}
            </pre>
          )}
          {activeTab === 'html' && (
            <iframe
              srcDoc={result.email?.html}
              title="Email HTML Preview"
              className="w-full rounded-lg border border-slate-700 bg-white"
              style={{ minHeight: '480px' }}
              sandbox="allow-same-origin"
            />
          )}
        </div>
      </div>

      {/* Extraction meta */}
      {(result.job_extraction || result.resume_extraction) && (
        <details className="card group cursor-pointer select-none">
          <summary className="flex items-center justify-between text-sm font-medium text-slate-400 hover:text-slate-200 transition-colors list-none">
            <span>Extraction Metadata</span>
            <ChevronDown className="w-4 h-4 transition-transform group-open:rotate-180" />
          </summary>
          <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs text-slate-400">
            {result.job_extraction && (
              <div className="space-y-1.5">
                <p className="text-slate-300 font-medium mb-2">Job Extraction</p>
                {Object.entries(result.job_extraction).map(([k, v]) => (
                  <div key={k} className="flex justify-between gap-2">
                    <span className="text-slate-500 capitalize">{k.replace(/_/g, ' ')}</span>
                    <span className="text-slate-300 text-right truncate max-w-[180px]">{String(v)}</span>
                  </div>
                ))}
              </div>
            )}
            {result.resume_extraction && (
              <div className="space-y-1.5">
                <p className="text-slate-300 font-medium mb-2">Resume Extraction</p>
                {Object.entries(result.resume_extraction).map(([k, v]) => (
                  <div key={k} className="flex justify-between gap-2">
                    <span className="text-slate-500 capitalize">{k.replace(/_/g, ' ')}</span>
                    <span className="text-slate-300 text-right truncate max-w-[180px]">{String(v)}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </details>
      )}
    </div>
  )
}

export default function EmailGenerator() {
  const [inputMode, setInputMode] = useState('files')
  const [provider, setProvider] = useState('openai')
  const [jobUrl, setJobUrl] = useState('')
  const [jobPost, setJobPost] = useState('')
  const [resumeText, setResumeText] = useState('')
  const [resumeFile, setResumeFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const fileRef = useRef(null)

  const handleGenerate = async (e) => {
    e.preventDefault()
    setError(null)
    setResult(null)

    if (inputMode === 'files') {
      if (!jobUrl.trim()) return toast.error('Please enter a job posting URL')
      if (!resumeFile) return toast.error('Please upload your resume PDF')
    } else {
      if (!jobPost.trim()) return toast.error('Please paste the job post text')
      if (!resumeText.trim()) return toast.error('Please paste your resume text')
    }

    setLoading(true)
    try {
      const data =
        inputMode === 'files'
          ? await generateEmailFromFiles({ jobUrl, resumeFile, modelProvider: provider })
          : await generateEmailFromText({ jobPost, resume: resumeText, modelProvider: provider })

      setResult(data)
      toast.success('Email generated successfully!')
      document.getElementById('result-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    } catch (err) {
      setError(err.message)
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-100 flex items-center gap-3">
          <span className="w-9 h-9 bg-brand-600/20 border border-brand-600/30 rounded-xl flex items-center justify-center">
            <Mail className="w-5 h-5 text-brand-400" />
          </span>
          Email Generator
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          Generate a tailored job application email from a job posting and your resume using AI.
        </p>
      </div>

      <form onSubmit={handleGenerate} className="space-y-6">
        <div className="card space-y-6">
          {/* Input mode toggle */}
          <div>
            <label className="label">Input Method</label>
            <div className="flex gap-2 p-1 bg-slate-800 rounded-xl w-fit">
              {INPUT_MODES.map(({ value, label, icon: Icon }) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setInputMode(value)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ` +
                    (inputMode === value
                      ? 'bg-brand-600 text-white shadow-lg shadow-brand-900/40'
                      : 'text-slate-400 hover:text-slate-200')}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {label}
                </button>
              ))}
            </div>
          </div>

          {/* Model provider */}
          <div>
            <label className="label" htmlFor="provider">AI Model</label>
            <select
              id="provider"
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
              className="input max-w-xs"
            >
              {PROVIDERS.map((p) => (
                <option key={p.value} value={p.value} className="bg-slate-800">
                  {p.label}
                </option>
              ))}
            </select>
          </div>

          {/* Mode: URL + PDF */}
          {inputMode === 'files' && (
            <>
              <div>
                <label className="label" htmlFor="jobUrl">
                  <span className="flex items-center gap-1.5"><Link className="w-3.5 h-3.5" /> Job Posting URL</span>
                </label>
                <input
                  id="jobUrl"
                  type="url"
                  value={jobUrl}
                  onChange={(e) => setJobUrl(e.target.value)}
                  placeholder="https://careers.company.com/job/123"
                  className="input"
                />
              </div>

              <div>
                <label className="label">
                  <span className="flex items-center gap-1.5"><Upload className="w-3.5 h-3.5" /> Resume (PDF)</span>
                </label>
                <div
                  onClick={() => fileRef.current?.click()}
                  onDrop={(e) => {
                    e.preventDefault()
                    const f = e.dataTransfer.files[0]
                    if (f?.type === 'application/pdf') setResumeFile(f)
                    else toast.error('Only PDF files are accepted')
                  }}
                  onDragOver={(e) => e.preventDefault()}
                  className={`relative flex flex-col items-center justify-center gap-3 p-8 border-2 border-dashed rounded-xl cursor-pointer transition-all ` +
                    (resumeFile
                      ? 'border-brand-500 bg-brand-900/10'
                      : 'border-slate-700 hover:border-brand-600 hover:bg-slate-800/50')}
                >
                  <input
                    ref={fileRef}
                    type="file"
                    accept=".pdf"
                    className="hidden"
                    onChange={(e) => setResumeFile(e.target.files[0] || null)}
                  />
                  {resumeFile ? (
                    <>
                      <FileText className="w-8 h-8 text-brand-400" />
                      <div className="text-center">
                        <p className="text-sm font-medium text-slate-100">{resumeFile.name}</p>
                        <p className="text-xs text-slate-500 mt-0.5">
                          {(resumeFile.size / 1024).toFixed(1)} KB &mdash;{' '}
                          <button
                            type="button"
                            onClick={(e) => { e.stopPropagation(); setResumeFile(null) }}
                            className="text-red-400 hover:text-red-300 underline"
                          >
                            Remove
                          </button>
                        </p>
                      </div>
                    </>
                  ) : (
                    <>
                      <Upload className="w-8 h-8 text-slate-500" />
                      <div className="text-center">
                        <p className="text-sm text-slate-400">
                          <span className="text-brand-400 font-medium">Click to upload</span> or drag & drop
                        </p>
                        <p className="text-xs text-slate-600 mt-1">PDF only, max 10 MB</p>
                      </div>
                    </>
                  )}
                </div>
              </div>
            </>
          )}

          {/* Mode: Paste Text */}
          {inputMode === 'text' && (
            <>
              <div>
                <label className="label" htmlFor="jobPost">Job Posting Text</label>
                <textarea
                  id="jobPost"
                  value={jobPost}
                  onChange={(e) => setJobPost(e.target.value)}
                  rows={8}
                  placeholder="Paste the full job description here…"
                  className="input resize-y font-mono text-xs leading-relaxed"
                />
              </div>
              <div>
                <label className="label" htmlFor="resumeText">Resume Text</label>
                <textarea
                  id="resumeText"
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                  rows={8}
                  placeholder="Paste your resume content here…"
                  className="input resize-y font-mono text-xs leading-relaxed"
                />
              </div>
            </>
          )}

          {/* Submit */}
          <div className="flex items-center gap-4 pt-2">
            <button type="submit" disabled={loading} className="btn-primary">
              {loading ? (
                <><Loader2 className="w-4 h-4 animate-spin" /> Generating…</>
              ) : (
                <><Sparkles className="w-4 h-4" /> Generate Email</>
              )}
            </button>
            {result && (
              <button
                type="button"
                onClick={() => { setResult(null); setError(null) }}
                className="btn-secondary"
              >
                Clear
              </button>
            )}
          </div>
        </div>
      </form>

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 p-4 bg-red-950/40 border border-red-800/50 rounded-xl text-red-300 text-sm">
          <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
          <p>{error}</p>
        </div>
      )}

      {/* Result */}
      {result && (
        <div id="result-section">
          <h2 className="text-lg font-semibold text-slate-100 mb-5 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-brand-400" />
            Generated Email
          </h2>
          <ResultSection result={result} />
        </div>
      )}
    </div>
  )
}
