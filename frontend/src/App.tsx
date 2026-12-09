
import { useState } from 'react'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

interface Source {
  source_id: number
  title: string
  source: string
  chunk_index: number
  text: string
}

interface Metrics {
  retrieval_time_seconds: number
  generation_time_seconds: number
  total_time_seconds: number
}

interface TokenUsage {
  prompt_tokens: number
  completion_tokens: number
  total_tokens: number
}

function App() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState<Source[]>([])
  const [loading, setLoading] = useState(false)

  const [metrics, setMetrics] = useState<Metrics | null>(null)
  const [tokenUsage, setTokenUsage] = useState<TokenUsage | null>(null)
  const [estimatedCost, setEstimatedCost] = useState<number | null>(null)

  const [documentText, setDocumentText] = useState('')
  const [documentTitle, setDocumentTitle] = useState('')
  const [ingestMessage, setIngestMessage] = useState('')
  const [ingestLoading, setIngestLoading] = useState(false)

  const [pdfLoading, setPdfLoading] = useState(false)
  const [pdfMessage, setPdfMessage] = useState('')

  async function handleFileUpload(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0]

    if (!file) return

    if (!file.name.toLowerCase().endsWith('.txt')) {
      alert('Please upload a .txt file')
      event.target.value = ''
      return
    }

    try {
      const text = await file.text()

      setDocumentText(text)
      setDocumentTitle(file.name.replace(/\.txt$/i, ''))
      setIngestMessage(
        'File loaded successfully. Click Ingest Document to store it.'
      )
    } catch (error) {
      console.error(error)
      setIngestMessage('Unable to read this file.')
    }
  }

  async function handlePdfUpload(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0]

    if (!file) return

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      alert('Please upload a PDF file')
      event.target.value = ''
      return
    }

    try {
      setPdfLoading(true)
      setPdfMessage('Uploading and processing PDF...')

      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/ingest-pdf`, {
        method: 'POST',
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'PDF upload failed')
      }

      setPdfMessage(
        `${data.message}. Stored ${data.stored_chunks} chunks from ${data.title}.`
      )
    } catch (error) {
      console.error(error)
      setPdfMessage(
        error instanceof Error
          ? error.message
          : 'Something went wrong during PDF upload.'
      )
    } finally {
      setPdfLoading(false)
      event.target.value = ''
    }
  }

  async function handleAsk() {
    if (!question.trim()) {
      alert('Please enter a question')
      return
    }

    try {
      setLoading(true)
      setAnswer('')
      setSources([])
      setMetrics(null)
      setTokenUsage(null)
      setEstimatedCost(null)

      const response = await fetch(`${API_URL}/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question }),
      })

      if (!response.ok) {
        throw new Error('Failed to get answer')
      }

      const data = await response.json()

      setAnswer(data.answer)
      setSources(data.sources || [])
      setMetrics(data.metrics)
      setTokenUsage(data.token_usage)
      setEstimatedCost(data.estimated_cost_usd)
    } catch (error) {
      console.error(error)
      setAnswer('Something went wrong. Please check your backend.')
    } finally {
      setLoading(false)
    }
  }

  async function handleIngest() {
    if (!documentText.trim()) {
      alert('Please enter or upload document text')
      return
    }

    try {
      setIngestLoading(true)
      setIngestMessage('')

      const response = await fetch(`${API_URL}/ingest`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: documentText,
          title: documentTitle.trim() || 'Untitled Document',
          source: 'manual_upload',
        }),
      })

      if (!response.ok) {
        throw new Error('Document ingestion failed')
      }

      const data = await response.json()

      setIngestMessage(
        `${data.message}. Stored ${data.stored_chunks} chunks.`
      )
    } catch (error) {
      console.error(error)
      setIngestMessage('Something went wrong during ingestion.')
    } finally {
      setIngestLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h2>RAG Assistant</h2>
        <span>Document Intelligence</span>
      </header>

      <main className="main">
        <h1>Ask your documents</h1>
        <p>Get intelligent answers backed by your uploaded documents.</p>

        <section className="question-section">
          <h3>Ask a question</h3>

          <input
            type="text"
            placeholder="What would you like to know?"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
          />

          <button onClick={handleAsk} disabled={loading}>
            {loading ? 'Thinking...' : 'Ask'}
          </button>
        </section>

        <section className="answer-section">
          <h3>Answer</h3>

          <p>{answer || 'Your answer will appear here.'}</p>

          {metrics && tokenUsage && estimatedCost !== null && (
            <div className="metrics-container">
              <h3>Performance Metrics</h3>

              <div className="metrics-grid">
                <div className="metric-card">
                  <span>Retrieval Time</span>
                  <strong>{metrics.retrieval_time_seconds}s</strong>
                </div>

                <div className="metric-card">
                  <span>Generation Time</span>
                  <strong>{metrics.generation_time_seconds}s</strong>
                </div>

                <div className="metric-card">
                  <span>Total Time</span>
                  <strong>{metrics.total_time_seconds}s</strong>
                </div>

                <div className="metric-card">
                  <span>Total Tokens</span>
                  <strong>{tokenUsage.total_tokens}</strong>
                </div>

                <div className="metric-card">
                  <span>Prompt Tokens</span>
                  <strong>{tokenUsage.prompt_tokens}</strong>
                </div>

                <div className="metric-card">
                  <span>Completion Tokens</span>
                  <strong>{tokenUsage.completion_tokens}</strong>
                </div>

                <div className="metric-card">
                  <span>Estimated Cost</span>
                  <strong>${estimatedCost.toFixed(8)}</strong>
                </div>
              </div>
            </div>
          )}

          {sources.length > 0 && (
            <div className="sources-container">
              <h3>Sources and citations</h3>

              {sources.map((source) => (
                <div className="source-card" key={source.source_id}>
                  <h4>
                    [{source.source_id}] {source.title}
                  </h4>

                  <p className="source-details">
                    Source: {source.source} | Chunk: {source.chunk_index}
                  </p>

                  <p>{source.text}</p>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="upload-section">
          <h3>Add your knowledge</h3>

          <h4>Upload a PDF file</h4>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handlePdfUpload}
          />

          {pdfLoading && <p>{pdfMessage}</p>}
          {!pdfLoading && pdfMessage && <p>{pdfMessage}</p>}

          <hr />

          <h4>Upload a text file</h4>

          <input
            type="file"
            accept=".txt,text/plain"
            onChange={handleFileUpload}
          />

          <p>Or paste your document text below:</p>

          <input
            type="text"
            placeholder="Document title"
            value={documentTitle}
            onChange={(event) => setDocumentTitle(event.target.value)}
          />

          <textarea
            placeholder="Paste your document text here..."
            rows={8}
            value={documentText}
            onChange={(event) => setDocumentText(event.target.value)}
          />

          <button onClick={handleIngest} disabled={ingestLoading}>
            {ingestLoading ? 'Ingesting...' : 'Ingest Document'}
          </button>

          {ingestMessage && <p>{ingestMessage}</p>}
        </section>
      </main>
    </div>
  )
}

export default App
