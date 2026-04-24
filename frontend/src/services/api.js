/**
 * src/services/api.js
 * Axios-based API client for the FastAPI backend.
 */
import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || ''

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120000, // 2 minutes for model inference
})

/** Summarise plain text */
export async function summarizeText(payload) {
  const { data } = await api.post('/summarize/text', payload)
  return data
}

/** Summarise an uploaded file (PDF or TXT) */
export async function summarizeFile(file, options = {}) {
  const form = new FormData()
  form.append('file', file)
  form.append('mode', options.mode || 'hybrid')
  form.append('length', options.length || 'medium')
  form.append('extract_keywords', options.extract_keywords ?? true)
  if (options.max_sentences) form.append('max_sentences', options.max_sentences)
  if (options.max_tokens)    form.append('max_tokens', options.max_tokens)

  const { data } = await api.post('/summarize/file', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

/** Fetch example texts for quick testing */
export async function getExamples() {
  const { data } = await api.get('/examples')
  return data.examples
}

/** Fetch available summarisation modes */
export async function getModels() {
  const { data } = await api.get('/models')
  return data
}

/** Health check */
export async function checkHealth() {
  const { data } = await api.get('/health')
  return data
}

/** Submit feedback */
export async function submitFeedback(payload) {
  const { data } = await api.post('/feedback', payload)
  return data
}
