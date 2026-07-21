import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { analyzeFile } from '../api/client'

const SAMPLE_CONTENT = `2024-01-15 14:30:05 张三
你好啊，最近怎么样？

2024-01-15 14:30:12 李四
还不错，刚忙完项目`

export default function Upload() {
  const navigate = useNavigate()
  const [dragging, setDragging] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleFile = useCallback(
    async (file: File) => {
      if (!file.name.endsWith('.txt')) {
        setError('请上传 .txt 格式的聊天记录文件')
        return
      }

      setLoading(true)
      setError(null)

      try {
        const result = await analyzeFile(file)
        sessionStorage.setItem('analyzeResult', JSON.stringify(result))
        sessionStorage.setItem('rawMessages', JSON.stringify(result.messages))
        navigate('/dashboard')
      } catch (err: unknown) {
        if (err && typeof err === 'object' && 'response' in err) {
          const resp = (err as { response?: { data?: { detail?: string } } }).response
          setError(resp?.data?.detail ?? '分析失败，请检查文件格式')
        } else {
          setError('无法连接后端服务，请确认后端已启动')
        }
      } finally {
        setLoading(false)
      }
    },
    [navigate],
  )

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setDragging(false)
      const file = e.dataTransfer.files[0]
      if (file) handleFile(file)
    },
    [handleFile],
  )

  const downloadSample = () => {
    const blob = new Blob([SAMPLE_CONTENT], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'wechat_sample.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <>
      {error && <div className="error-banner">{error}</div>}

      <div
        className={`upload-zone ${dragging ? 'dragging' : ''}`}
        onDragOver={(e) => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        onClick={() => document.getElementById('file-input')?.click()}
      >
        <input
          id="file-input"
          type="file"
          accept=".txt"
          onChange={(e) => {
            const file = e.target.files?.[0]
            if (file) handleFile(file)
          }}
        />
        {loading ? (
          <div className="loading-overlay" style={{ justifyContent: 'center' }}>
            <div className="spinner" />
            <span>正在分析，请稍候...</span>
          </div>
        ) : (
          <>
            <p style={{ fontSize: '1.1rem', margin: '0 0 8px' }}>
              拖拽文件到此处，或点击选择文件
            </p>
            <p style={{ color: '#64748b', margin: 0 }}>支持微信导出的 .txt 聊天记录</p>
          </>
        )}
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <h2>支持的文件格式</h2>
        <div className="format-guide">
          <p>每行消息以「日期 时间 发送者」开头，消息内容在下一行：</p>
          <pre>{`2024-01-15 14:30:05 张三
你好啊

2024-01-15 14:30:12 李四
在的`}</pre>
          <p>日期支持 <code>2024-01-15</code> 或 <code>2024/01/15</code> 格式，文件编码支持 UTF-8 和 GBK。</p>
        </div>
        <button className="btn btn-secondary" onClick={downloadSample} style={{ marginTop: 12 }}>
          下载样例文件
        </button>
      </div>

      <div className="info-banner" style={{ marginTop: 20 }}>
        数据仅在内存中处理，不会写入数据库。AI 总结需配置后端 LLM API Key。
      </div>
    </>
  )
}
