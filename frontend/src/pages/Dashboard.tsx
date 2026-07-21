import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import StatsCharts from '../components/StatsCharts'
import { generateSummary } from '../api/client'
import type { AnalyzeResponse, Message } from '../types'

function formatTimeRange(start: string | null, end: string | null): string {
  if (!start || !end) return '-'
  const s = new Date(start).toLocaleDateString('zh-CN')
  const e = new Date(end).toLocaleDateString('zh-CN')
  return `${s} ~ ${e}`
}

export default function Dashboard() {
  const [data, setData] = useState<AnalyzeResponse | null>(null)
  const [summary, setSummary] = useState<string | null>(null)
  const [summaryLoading, setSummaryLoading] = useState(false)
  const [summaryError, setSummaryError] = useState<string | null>(null)
  const [style, setStyle] = useState<'brief' | 'detailed'>('brief')
  const [chunksProcessed, setChunksProcessed] = useState(0)

  useEffect(() => {
    const raw = sessionStorage.getItem('analyzeResult')
    if (raw) {
      setData(JSON.parse(raw) as AnalyzeResponse)
    }
  }, [])

  const handleSummary = async () => {
    if (!data) return
    setSummaryLoading(true)
    setSummaryError(null)

    const messages: Message[] = (() => {
      const stored = sessionStorage.getItem('rawMessages')
      if (stored) return JSON.parse(stored) as Message[]
      return data.messages ?? []
    })()

    if (messages.length === 0) {
      setSummaryError('无法获取原始消息，请重新上传文件后再试')
      setSummaryLoading(false)
      return
    }

    try {
      const result = await generateSummary(messages, style)
      setSummary(result.summary)
      setChunksProcessed(result.chunks_processed)
    } catch (err: unknown) {
      if (err && typeof err === 'object' && 'response' in err) {
        const resp = (err as { response?: { data?: { detail?: string } } }).response
        setSummaryError(resp?.data?.detail ?? 'AI 总结失败')
      } else {
        setSummaryError('无法连接后端服务')
      }
    } finally {
      setSummaryLoading(false)
    }
  }

  if (!data) {
    return (
      <>
        <Link to="/" className="back-link">
          ← 返回上传
        </Link>
        <div className="info-banner">暂无分析结果，请先上传聊天记录文件。</div>
      </>
    )
  }

  const { stats, sentiment } = data

  return (
    <>
      <Link to="/" className="back-link">
        ← 重新上传
      </Link>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="label">总消息数</div>
          <div className="value">{stats.total_messages}</div>
        </div>
        <div className="stat-card">
          <div className="label">文本消息</div>
          <div className="value">{stats.text_messages}</div>
        </div>
        <div className="stat-card">
          <div className="label">参与人数</div>
          <div className="value">{stats.participant_count}</div>
        </div>
        <div className="stat-card">
          <div className="label">时间跨度</div>
          <div className="value" style={{ fontSize: '1rem' }}>
            {formatTimeRange(stats.time_range.start, stats.time_range.end)}
          </div>
        </div>
      </div>

      {data.parse_errors.length > 0 && (
        <div className="info-banner">
          解析过程中有 {data.parse_errors.length} 条警告（不影响已解析的消息展示）。
        </div>
      )}

      <StatsCharts stats={stats} sentiment={sentiment} />

      <div className="card">
        <h2>AI 对话总结</h2>
        <div className="summary-controls">
          <select
            value={style}
            onChange={(e) => setStyle(e.target.value as 'brief' | 'detailed')}
          >
            <option value="brief">简洁</option>
            <option value="detailed">详细</option>
          </select>
          <button
            className="btn btn-primary"
            onClick={handleSummary}
            disabled={summaryLoading}
          >
            {summaryLoading ? '生成中...' : '生成 AI 总结'}
          </button>
          {chunksProcessed > 0 && (
            <span style={{ color: '#64748b', fontSize: '0.85rem' }}>
              已处理 {chunksProcessed} 个文本块
            </span>
          )}
        </div>

        {summaryError && <div className="error-banner">{summaryError}</div>}

        {summaryLoading && (
          <div className="loading-overlay">
            <div className="spinner" />
            <span>正在调用 AI 生成总结，长对话可能需要一些时间...</span>
          </div>
        )}

        {summary && (
          <div className="summary-box">
            <ReactMarkdown>{summary}</ReactMarkdown>
          </div>
        )}
      </div>
    </>
  )
}
