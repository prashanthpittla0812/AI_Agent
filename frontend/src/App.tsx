import { useState, useEffect, useCallback } from 'react'
import DropZone from './DropZone'
import DocList from './DocList'
import ChatPanel from './ChatPanel'
import { uploadFile, listDocuments, deleteDocument, clearAll, getExtensions } from './api'
import type { Document } from './types'
import './App.css'

const DEFAULT_EXTENSIONS = [
  '.csv',
  '.docx',
  '.jpeg',
  '.jpg',
  '.m4a',
  '.md',
  '.mp3',
  '.pdf',
  '.png',
  '.txt',
  '.wav',
  '.webm',
]

function App() {
  const [documents, setDocuments] = useState<Document[]>([])
  const [extensions, setExtensions] = useState<string[]>(DEFAULT_EXTENSIONS)
  const [uploading, setUploading] = useState(false)
  const [toast, setToast] = useState<{ msg: string; type: 'success' | 'error' } | null>(null)

  const showToast = (msg: string, type: 'success' | 'error' = 'success') => {
    setToast({ msg, type })
    setTimeout(() => setToast(null), 3000)
  }

  const loadDocs = useCallback(async () => {
    try {
      const data = await listDocuments()
      setDocuments(data.documents)
    } catch {
      // server might not be ready yet
    }
  }, [])

  useEffect(() => {
    getExtensions()
      .then((d) => setExtensions(Array.from(new Set([...DEFAULT_EXTENSIONS, ...d.extensions])).sort()))
      .catch(() => {})
    listDocuments().then((data) => setDocuments(data.documents)).catch(() => {})
  }, [])

  const handleUpload = async (file: File) => {
    setUploading(true)
    try {
      const res = await uploadFile(file)
      if (res.status === 'success') {
        showToast(`${res.filename} indexed (${res.chunks} chunk${res.chunks !== 1 ? 's' : ''})`)
      } else if (res.status === 'skipped') {
        showToast(`${file.name} already exists`, 'error')
      }
      await loadDocs()
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Upload failed'
      showToast(msg, 'error')
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await deleteDocument(id)
      await loadDocs()
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Delete failed'
      showToast(msg, 'error')
    }
  }

  const handleClear = async () => {
    try {
      await clearAll()
      setDocuments([])
      showToast('All documents cleared')
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Clear failed'
      showToast(msg, 'error')
    }
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h1>Knowledge Assistant</h1>
          <p className="sidebar-sub">Upload documents and ask questions</p>
        </div>
        <div className="sidebar-body">
          <DropZone onUpload={handleUpload} uploading={uploading} acceptedExtensions={extensions} />
          <DocList documents={documents} onDelete={handleDelete} onClear={handleClear} />
        </div>
      </aside>

      <main className="main">
        <ChatPanel />
      </main>

      {toast && (
        <div className={`toast ${toast.type}`}>
          {toast.msg}
        </div>
      )}
    </div>
  )
}

export default App
