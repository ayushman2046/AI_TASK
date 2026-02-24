import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Mail, Users, Package, Activity, ArrowRight, CheckCircle, XCircle, Loader2 } from 'lucide-react'
import { getHealth } from '../services/api'

const features = [
  {
    icon: Mail,
    title: 'Email Generator',
    description: 'Generate tailored job application emails from a job URL + your PDF resume using GPT-4o or Claude.',
    to: '/generate',
    accent: 'brand',
  },
  {
    icon: Users,
    title: 'Users',
    description: 'Create, view, and delete users stored in MongoDB.',
    to: '/users',
    accent: 'indigo',
  },
  {
    icon: Package,
    title: 'Items',
    description: 'Manage items in the database with full CRUD support.',
    to: '/items',
    accent: 'violet',
  },
]

const accentClasses = {
  brand:  { bg: 'bg-brand-600/20',  border: 'border-brand-600/30',  icon: 'text-brand-400',  btn: 'text-brand-400 group-hover:text-brand-300' },
  indigo: { bg: 'bg-indigo-600/20', border: 'border-indigo-600/30', icon: 'text-indigo-400', btn: 'text-indigo-400 group-hover:text-indigo-300' },
  violet: { bg: 'bg-violet-600/20', border: 'border-violet-600/30', icon: 'text-violet-400', btn: 'text-violet-400 group-hover:text-violet-300' },
}

function HealthBadge() {
  const [status, setStatus] = useState('loading')
  const [dbStatus, setDbStatus] = useState(null)

  useEffect(() => {
    getHealth()
      .then((data) => {
        setStatus(data.status === 'healthy' ? 'healthy' : 'degraded')
        setDbStatus(data.database)
      })
      .catch(() => setStatus('offline'))
  }, [])

  if (status === 'loading')
    return (
      <div className="flex items-center gap-2 text-slate-400 text-sm">
        <Loader2 className="w-4 h-4 animate-spin" /> Checking API…
      </div>
    )

  return (
    <div className="flex items-center gap-3 text-sm">
      {status === 'healthy' ? (
        <CheckCircle className="w-5 h-5 text-emerald-400" />
      ) : (
        <XCircle className="w-5 h-5 text-red-400" />
      )}
      <span className={status === 'healthy' ? 'text-emerald-300' : 'text-red-300'}>
        API {status === 'healthy' ? 'Online' : 'Offline'}
      </span>
      {dbStatus && (
        <span className="text-slate-500">
          &mdash; DB: <span className="text-slate-400">{dbStatus}</span>
        </span>
      )}
    </div>
  )
}

export default function Home() {
  return (
    <div className="space-y-12">
      {/* Hero */}
      <div className="text-center pt-8 pb-4 space-y-5">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-brand-900/40 border border-brand-700/40 rounded-full text-brand-300 text-xs font-medium">
          <Activity className="w-3 h-3" />
          LangGraph · OpenAI / Anthropic · MongoDB
        </div>

        <h1 className="text-4xl sm:text-5xl font-bold text-slate-100 tracking-tight">
          AI Job Email{' '}
          <span className="bg-gradient-to-r from-brand-400 to-violet-400 bg-clip-text text-transparent">
            Generator
          </span>
        </h1>

        <p className="max-w-xl mx-auto text-slate-400 text-lg leading-relaxed">
          Paste a job URL, upload your resume, and let AI craft a compelling, personalized application email in seconds.
        </p>

        <div className="flex items-center justify-center gap-4 pt-2">
          <Link to="/generate" className="btn-primary text-base px-7 py-3">
            <Mail className="w-5 h-5" />
            Start Generating
          </Link>
          <a
            href="http://localhost:5000"
            target="_blank"
            rel="noreferrer"
            className="btn-secondary text-base px-6 py-3"
          >
            API Docs
          </a>
        </div>

        <div className="flex items-center justify-center pt-2">
          <HealthBadge />
        </div>
      </div>

      {/* Feature cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {features.map(({ icon: Icon, title, description, to, accent }) => {
          const a = accentClasses[accent]
          return (
            <Link
              key={to}
              to={to}
              className="card group hover:border-slate-700 hover:-translate-y-0.5 transition-all duration-200 flex flex-col"
            >
              <div className={`w-10 h-10 rounded-xl ${a.bg} border ${a.border} flex items-center justify-center mb-4`}>
                <Icon className={`w-5 h-5 ${a.icon}`} />
              </div>
              <h3 className="font-semibold text-slate-100 mb-2">{title}</h3>
              <p className="text-sm text-slate-400 leading-relaxed flex-1">{description}</p>
              <div className={`flex items-center gap-1 mt-4 text-sm font-medium ${a.btn} transition-colors`}>
                Open <ArrowRight className="w-3.5 h-3.5 transition-transform group-hover:translate-x-1" />
              </div>
            </Link>
          )
        })}
      </div>

      {/* How it works */}
      <div className="card space-y-6">
        <h2 className="text-lg font-semibold text-slate-100">How it works</h2>
        <ol className="space-y-4">
          {[
            ['Provide job details', 'Enter the job posting URL or paste the description text directly.'],
            ['Upload your resume', 'Upload your PDF resume — it\'s extracted automatically (OCR-backed for scanned files).'],
            ['Choose an AI model', 'Pick between OpenAI GPT-4o or Anthropic Claude for generation.'],
            ['Get your email', 'The AI agent extracts keywords, matches your skills, and drafts a polished email — subject line included.'],
          ].map(([title, desc], i) => (
            <li key={i} className="flex items-start gap-4">
              <span className="w-7 h-7 rounded-full bg-brand-600/20 border border-brand-600/30 text-brand-400 text-xs font-bold flex items-center justify-center flex-shrink-0 mt-0.5">
                {i + 1}
              </span>
              <div>
                <p className="font-medium text-slate-200 text-sm">{title}</p>
                <p className="text-sm text-slate-400 mt-0.5">{desc}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </div>
  )
}
