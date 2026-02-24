import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000, // 2 min – AI generation can be slow
})

api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const message =
      err.response?.data?.error ||
      err.response?.data?.message ||
      err.message ||
      'Something went wrong'
    return Promise.reject(new Error(message))
  },
)

// ── Health ────────────────────────────────────────────────────────────────────
export const getHealth = () => axios.get('/health').then((r) => r.data)

// ── Email Agent ───────────────────────────────────────────────────────────────

/**
 * Generate email from raw text (job post + resume text)
 */
export const generateEmailFromText = ({ jobPost, resume, modelProvider = 'openai' }) =>
  api.post('/agent/generate-job-email', {
    job_post: jobPost,
    resume,
    model_provider: modelProvider,
  })

/**
 * Generate email from URL + PDF file upload
 */
export const generateEmailFromFiles = ({ jobUrl, resumeFile, modelProvider = 'openai' }) => {
  const form = new FormData()
  form.append('job_url', jobUrl)
  form.append('resume', resumeFile)
  form.append('model_provider', modelProvider)
  return api.post('/agent/generate-job-email-from-files', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

// ── Users ─────────────────────────────────────────────────────────────────────
export const getUsers = () => api.get('/users')
export const createUser = (data) => api.post('/users', data)
export const getUserById = (id) => api.get(`/users/${id}`)
export const deleteUser = (id) => api.delete(`/users/${id}`)

// ── Items ─────────────────────────────────────────────────────────────────────
export const getItems = () => api.get('/items')
export const createItem = (data) => api.post('/items', data)
export const getItemById = (id) => api.get(`/items/${id}`)
export const deleteItem = (id) => api.delete(`/items/${id}`)
