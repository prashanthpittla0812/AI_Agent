import type { Document } from './types'

interface DocListProps {
  documents: Document[]
  onDelete: (id: string) => void
  onClear: () => void
}

const FILE_ICONS: Record<string, string> = {
  text: '\u{1F4C4}',
  image: '\u{1F5BC}',
  pdf: '\u{1F4D1}',
  audio: '\u{1F3A7}',
}

function formatTime(ts: string) {
  try {
    const d = new Date(ts)
    return d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ts
  }
}

export default function DocList({ documents, onDelete, onClear }: DocListProps) {
  return (
    <div className="doclist">
      <div className="doclist-header">
        <h2>Documents</h2>
        {documents.length > 0 && (
          <button className="btn-clear" onClick={onClear} title="Clear all documents">
            Clear all
          </button>
        )}
      </div>
      {documents.length === 0 ? (
        <div className="doclist-empty">No documents yet</div>
      ) : (
        <div className="doclist-items">
          {documents.map((doc) => (
            <div key={doc.id} className="doc-item">
              <span className="doc-icon">{FILE_ICONS[doc.file_type] || '\u{1F4C1}'}</span>
              <div className="doc-info">
                <div className="doc-name">{doc.filename}</div>
                <div className="doc-meta">
                  {doc.file_type} &middot; {doc.chunks} chunk{doc.chunks > 1 ? 's' : ''} &middot; {formatTime(doc.timestamp)}
                </div>
              </div>
              <button className="btn-delete" onClick={() => onDelete(doc.id)} title="Delete">
                &times;
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
