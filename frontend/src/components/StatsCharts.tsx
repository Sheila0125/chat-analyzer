import ReactECharts from 'echarts-for-react'
import type { StatsResult, SentimentResult } from '../types'

interface Props {
  stats: StatsResult
  sentiment: SentimentResult
}

export default function StatsCharts({ stats, sentiment }: Props) {
  const hourOption = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: stats.messages_by_hour.map((h) => `${h.hour}:00`),
    },
    yAxis: { type: 'value', name: '消息数' },
    series: [
      {
        type: 'bar',
        data: stats.messages_by_hour.map((h) => h.count),
        itemStyle: { color: '#4f46e5' },
      },
    ],
  }

  const dateOption = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: stats.messages_by_date.map((d) => d.date),
    },
    yAxis: { type: 'value', name: '消息数' },
    series: [
      {
        type: 'line',
        smooth: true,
        data: stats.messages_by_date.map((d) => d.count),
        itemStyle: { color: '#06b6d4' },
        areaStyle: { color: 'rgba(6, 182, 212, 0.15)' },
      },
    ],
  }

  const senderOption = {
    tooltip: { trigger: 'axis' },
    grid: { left: 80 },
    xAxis: { type: 'value' },
    yAxis: {
      type: 'category',
      data: stats.sender_rankings.map((s) => s.sender).reverse(),
    },
    series: [
      {
        type: 'bar',
        data: stats.sender_rankings.map((s) => s.count).reverse(),
        itemStyle: { color: '#8b5cf6' },
      },
    ],
  }

  const sentimentPieOption = {
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        data: [
          { value: sentiment.distribution.positive, name: '积极', itemStyle: { color: '#22c55e' } },
          { value: sentiment.distribution.neutral, name: '中性', itemStyle: { color: '#94a3b8' } },
          { value: sentiment.distribution.negative, name: '消极', itemStyle: { color: '#ef4444' } },
        ],
      },
    ],
  }

  const sentimentTrendOption = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: sentiment.by_date.map((d) => d.date),
    },
    yAxis: { type: 'value', name: '情感分', min: 0, max: 1 },
    series: [
      {
        type: 'line',
        smooth: true,
        data: sentiment.by_date.map((d) => d.avg_score),
        itemStyle: { color: '#f59e0b' },
      },
    ],
  }

  return (
    <div className="charts-grid">
      <div className="card">
        <h2>按小时活跃分布</h2>
        <div className="chart-container">
          <ReactECharts option={hourOption} style={{ height: '100%' }} />
        </div>
      </div>
      <div className="card">
        <h2>按日消息量</h2>
        <div className="chart-container">
          <ReactECharts option={dateOption} style={{ height: '100%' }} />
        </div>
      </div>
      <div className="card">
        <h2>发言排行</h2>
        <div className="chart-container">
          <ReactECharts option={senderOption} style={{ height: '100%' }} />
        </div>
      </div>
      <div className="card">
        <h2>情感分布</h2>
        <div className="chart-container">
          <ReactECharts option={sentimentPieOption} style={{ height: '100%' }} />
        </div>
      </div>
      <div className="card">
        <h2>情感趋势</h2>
        <div className="chart-container">
          <ReactECharts option={sentimentTrendOption} style={{ height: '100%' }} />
        </div>
      </div>
    </div>
  )
}
