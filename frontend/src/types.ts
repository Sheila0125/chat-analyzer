export interface ParseError {
  line_number: number
  line_content: string
  message: string
}

export interface StatsResult {
  total_messages: number
  text_messages: number
  participant_count: number
  participants: string[]
  sender_rankings: { sender: string; count: number }[]
  messages_by_date: { date: string; count: number }[]
  messages_by_hour: { hour: number; count: number }[]
  time_range: { start: string | null; end: string | null }
}

export interface SentimentDistribution {
  negative: number
  neutral: number
  positive: number
}

export interface SentimentBySender {
  sender: string
  avg_score: number
  message_count: number
  label: string
}

export interface SentimentByDate {
  date: string
  avg_score: number
  negative: number
  neutral: number
  positive: number
}

export interface SentimentResult {
  distribution: SentimentDistribution
  by_sender: SentimentBySender[]
  by_date: SentimentByDate[]
  analyzed_count: number
  skipped_count: number
}

export interface AnalyzeResponse {
  stats: StatsResult
  sentiment: SentimentResult
  message_count: number
  messages: Message[]
  parse_errors: ParseError[]
}

export interface Message {
  timestamp: string
  sender: string
  content: string
  msg_type: 'text' | 'system' | 'media'
}

export interface SummaryResponse {
  summary: string
  chunks_processed: number
}
