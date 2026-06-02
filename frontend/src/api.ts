const API = '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${url}`, options)
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export async function healthCheck() {
  return request<{ status: string; app: string }>('/health')
}

export async function getExtensions() {
  return request<{ extensions: string[] }>('/extensions')
}

export async function uploadFile(file: File) {
  const form = new FormData()
  form.append('file', file)
  return request<{
    status: string
    doc_id?: string
    filename?: string
    file_type?: string
    chunks?: number
    message?: string
  }>('/upload', { method: 'POST', body: form })
}

export async function listDocuments() {
  return request<{ documents: { id: string; filename: string; file_type: string; chunks: number; timestamp: string }[] }>(
    '/documents'
  )
}

export async function deleteDocument(id: string) {
  return request<{ status: string; doc_id: string }>(`/documents/${id}`, { method: 'DELETE' })
}

export async function queryDocuments(question: string) {
  return request<{ answer: string; sources: { filename: string; file_type: string; content: string }[] }>('/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
}

export async function clearAll() {
  return request<{ status: string }>('/clear', { method: 'POST' })
}
