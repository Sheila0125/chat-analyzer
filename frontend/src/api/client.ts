import axios from 'axios'
import type { AnalyzeResponse, Message, SummaryResponse } from '../types'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export async function analyzeFile(file: File): Promise<AnalyzeResponse> {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post<AnalyzeResponse>('/analyze', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function generateSummary(
  messages: Message[],
  style: 'brief' | 'detailed' = 'brief',
): Promise<SummaryResponse> {
  const { data } = await api.post<SummaryResponse>('/summary', {
    messages,
    style,
  })
  return data
}

export async function checkHealth(): Promise<boolean> {
  try {
    await api.get('/health')
    return true
  } catch {
    return false
  }
}
