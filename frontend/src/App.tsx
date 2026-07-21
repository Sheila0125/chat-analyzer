import { Routes, Route } from 'react-router-dom'
import Upload from './pages/Upload'
import Dashboard from './pages/Dashboard'

export default function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>微信聊天记录分析</h1>
        <p>上传微信导出的 txt 文件，获取统计、情感分析与 AI 总结</p>
      </header>
      <Routes>
        <Route path="/" element={<Upload />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </div>
  )
}
