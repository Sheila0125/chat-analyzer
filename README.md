# 微信聊天记录分析

自部署 Web 工具：上传微信导出的 txt 聊天记录，获取基础统计、情感分析与 AI 总结。

## 功能

- **基础统计**：消息总量、参与人数、日/小时活跃分布、发言排行
- **情感分析**：基于 SnowNLP 的中文情感分布与趋势
- **AI 总结**：通过 OpenAI 兼容 API（DeepSeek、通义、OpenAI 等）生成对话摘要

## 隐私说明

- 上传文件**仅在服务端内存中解析**，默认不写入磁盘、不入数据库
- 分析结果保存在浏览器 `sessionStorage`，刷新页面后失效
- AI 总结会将聊天内容发送至你配置的 LLM 服务商

## 支持的文件格式

微信 txt 导出，每行消息以「日期 时间 发送者」开头：

```
2024-01-15 14:30:05 张三
你好啊

2024-01-15 14:30:12 李四
在的
```

- 日期支持 `2024-01-15` 或 `2024/01/15`
- 编码支持 UTF-8、GBK
- 最大文件 20 MB（可在 `.env` 中调整）

项目内置样例文件：[`samples/wechat_sample.txt`](samples/wechat_sample.txt)

## 快速开始

### 1. 后端

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，填入 LLM_API_KEY（AI 总结功能需要）

uvicorn app.main:app --reload --port 8000
```

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 http://localhost:5173 ，上传 txt 文件即可分析。

### 3. Docker Compose（可选）

```bash
cp backend/.env.example backend/.env
# 编辑 backend/.env

docker compose up --build
```

访问 http://localhost:3000

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `LLM_API_KEY` | LLM API 密钥 | （必填，用于 AI 总结） |
| `LLM_BASE_URL` | API 地址 | `https://api.openai.com/v1` |
| `LLM_MODEL` | 模型名称 | `gpt-4o-mini` |
| `MAX_UPLOAD_SIZE_MB` | 最大上传大小 | `20` |
| `CORS_ORIGINS` | 允许的前端来源 | `http://localhost:5173` |

DeepSeek 示例：

```
LLM_API_KEY=sk-xxx
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

## API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| POST | `/api/analyze` | 上传 txt 文件，返回统计与情感分析 |
| POST | `/api/summary` | 传入消息列表，生成 AI 总结 |

## 项目结构

```
chat-analyzer/
├── backend/          # FastAPI 后端
├── frontend/         # React + Vite 前端
├── samples/          # 样例聊天记录
└── docker-compose.yml
```

## 微信导出说明

微信官方不提供统一的 txt 导出。你可以：

1. 使用 PC 端备份工具导出 txt
2. 使用第三方导出工具
3. 手动整理为上述格式

若解析失败，请对照样例文件检查日期、时间、发送者行的格式。

## 开发

```bash
# 后端测试解析
cd backend
python scripts/smoke_test.py
```
