import { useState, useRef, useEffect } from 'react'
import { queryDocuments } from './api'
import type { Source } from './types'

interface Message {
  role: 'user' | 'assistant'
  content: string
  sources?: Source[]
}

export default function ChatPanel() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'Upload a document, then ask me anything about it.' },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [expandedSource, setExpandedSource] = useState<number | null>(null)
  const endRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  const onSubmit = async () => {
    const q = input.trim()
    if (!q || loading) return
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: q }])
    setExpandedSource(null)
    setLoading(true)

    try {
      const data = await queryDocuments(q)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.answer, sources: data.sources },
      ])
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Request failed'
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${msg}` },
      ])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleKey = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      onSubmit()
    }
  }

  return (
    <div className="chat">
      <div className="chat-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`msg ${msg.role}`}>
            <div className="msg-bubble">
              <div className="msg-content">{msg.content}</div>
              {msg.sources && msg.sources.length > 0 && (
                <div className="msg-sources">
                  <button
                    className="source-toggle"
                    onClick={() => setExpandedSource(expandedSource === i ? null : i)}
                  >
                    {msg.sources.length} source{msg.sources.length > 1 ? 's' : ''}
                    <span className={`chevron ${expandedSource === i ? 'open' : ''}`}>&#9660;</span>
                  </button>
                  {expandedSource === i && (
                    <div className="source-list">
                      {msg.sources.map((src, j) => (
                        <div key={j} className="source-item">
                          <div className="source-head">
                            <span className="source-file">{src.filename}</span>
                            <span className="source-type">{src.file_type}</span>
                          </div>
                          <pre className="source-text">{src.content}</pre>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="msg assistant">
            <div className="msg-bubble">
              <div className="typing-indicator"><span /><span /><span /></div>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="chat-input-bar">
        <textarea
          ref={inputRef}
          className="chat-input"
          placeholder="Ask a question about your documents..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKey}
          rows={1}
          disabled={loading}
        />
        <button className="btn-send" onClick={onSubmit} disabled={!input.trim() || loading}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </div>
    </div>
  )
}
