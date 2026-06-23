import { useState, useRef } from 'react'
import { sendChatMessage } from '../api/client.js'
import EvidencePanel from '../components/EvidencePanel.jsx'

const SUGGESTED = [
  "Vibration monitoring for industrial machinery in high-temperature environments",
  "Wireless data logger for predictive maintenance on rotating equipment",
  "High-speed DAQ for transient event capture in power electronics",
  "Software platform for real-time signal analysis with LabVIEW integration",
]

export default function ChatWorkspace({ result, setResult }) {
  const [messages, setMessages] = useState([
    { role: 'ai', text: "Hi! Describe your application or requirement and I'll recommend matching NI and Endaq products." }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const scrollRef = useRef(null)

  async function handleSend(text) {
    const message = (text ?? input).trim()
    if (!message || loading) return
    setMessages(prev => [...prev, { role: 'user', text: message }])
    setInput('')
    setLoading(true)
    try {
      const res = await sendChatMessage(message)
      setResult(res)
      setMessages(prev => [...prev, { role: 'ai', text: res.summary }])
    } catch (e) {
      setMessages(prev => [...prev, { role: 'ai', text: `Error: ${e.message}` }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="page-title">Chat Workspace</div>
      <div className="page-subtitle">
        Describe your requirement in natural language to get NI &amp; Endaq product recommendations.
      </div>

      <div className="chat-shell">
        <div className="glass chat-panel">
          <div className="messages" ref={scrollRef}>
            {messages.map((m, i) => (
              <div className={`bubble ${m.role}`} key={i}>{m.text}</div>
            ))}
            {loading && <div className="bubble ai">Analyzing requirement and retrieving matches…</div>}
          </div>

          <div className="suggested">
            {SUGGESTED.map((s, i) => (
              <div className="chip" key={i} onClick={() => handleSend(s)}>{s}</div>
            ))}
          </div>

          <div className="input-row">
            <textarea
              className="text-input"
              rows={2}
              placeholder="e.g. I need a vibration monitoring solution for industrial machinery..."
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  handleSend()
                }
              }}
            />
            <button className="btn-primary" onClick={() => handleSend()} disabled={loading}>
              Send
            </button>
          </div>
        </div>

        <EvidencePanel result={result} loading={loading} />
      </div>
    </div>
  )
}
