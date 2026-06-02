import { useState, useRef, useCallback } from 'react'

interface DropZoneProps {
  onUpload: (file: File) => void
  uploading: boolean
  acceptedExtensions: string[]
}

const ICON = (
  <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
    <polyline points="17 8 12 3 7 8" />
    <line x1="12" y1="3" x2="12" y2="15" />
  </svg>
)

const FILE_GROUPS = [
  { label: 'Documents', extensions: ['.pdf', '.txt', '.md', '.csv', '.docx'] },
  { label: 'Images', extensions: ['.png', '.jpg', '.jpeg'] },
  { label: 'Audio', extensions: ['.mp3', '.wav', '.m4a', '.webm'] },
]

function formatSupportedExtensions(acceptedExtensions: string[]) {
  const accepted = new Set(acceptedExtensions)
  const groups = FILE_GROUPS
    .map(({ label, extensions }) => ({
      label,
      extensions: extensions.filter((ext) => accepted.has(ext)),
    }))
    .filter(({ extensions }) => extensions.length > 0)

  if (groups.length === 0) return ''

  return groups
    .map(({ label, extensions }) => `${label}: ${extensions.join(', ')}`)
    .join(' | ')
}

export default function DropZone({ onUpload, uploading, acceptedExtensions }: DropZoneProps) {
  const [dragOver, setDragOver] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)
  const supportedText = formatSupportedExtensions(acceptedExtensions)

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) onUpload(file)
  }, [onUpload])

  const handleChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) onUpload(file)
    if (inputRef.current) inputRef.current.value = ''
  }, [onUpload])

  return (
    <div
      className={`dropzone ${dragOver ? 'dragover' : ''} ${uploading ? 'uploading' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
    >
      <input ref={inputRef} type="file" hidden onChange={handleChange} accept={acceptedExtensions.join(',')} />
      <div className="dropzone-icon">{ICON}</div>
      <div className="dropzone-text">
        {uploading ? 'Uploading...' : 'Drop a file here or click to browse'}
      </div>
      <div className="dropzone-hint">
        {supportedText ? `Supported: ${supportedText}` : ''}
      </div>
    </div>
  )
}
