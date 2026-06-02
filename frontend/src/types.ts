export interface HealthResponse {
  status: string
  app: string
}

export interface UploadResponse {
  status: string
  doc_id?: string
  filename?: string
  file_type?: string
  chunks?: number
  message?: string
}

export interface Document {
  id: string
  filename: string
  file_type: string
  chunks: number
  timestamp: string
}

export interface Source {
  filename: string
  file_type: string
  content: string
}

export interface QueryResponse {
  answer: string
  sources: Source[]
}

export interface ExtensionsResponse {
  extensions: string[]
}

export type FileType = 'text' | 'image' | 'pdf' | 'audio'
