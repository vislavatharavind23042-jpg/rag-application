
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

type UploadTab = 'pdf' | 'txt' | 'paste'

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

  const [uploadTab, setUploadTab] = useState<UploadTab>('pdf')
  const [selectedPdf, setSelectedPdf] = useState<File | null>(null)
  const [selectedTxt, setSelectedTxt] = useState<File | null>(null)

  async function handleTxtUpload(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (!file) return

    if (!file.name.toLowerCase().endsWith('.txt')) {
      setIngestMessage('Please select a TXT file.')
      event.target.value = ''
      return
    }

    try {
      const text = await file.text()
      setDocumentText(text)
      setDocumentTitle(file.name.replace(/\.txt$/i, ''))
      setSelectedTxt(file)
      setIngestMessage('File loaded. Click Ingest Document to store it.')
    } catch (error) {
      console.error(error)
      setIngestMessage('Unable to read this file.')
    }

    event.target.value = ''
  }

  async function handlePdfUpload() {
    if (!selectedPdf) {
      setPdfMessage('Please select a PDF file first.')
      return
    }

    try {
      setPdfLoading(true)
      setPdfMessage('Uploading and processing PDF...')

      const formData = new FormData()
      formData.append('file', selectedPdf)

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
      setSelectedPdf(null)
    } catch (error) {
      console.error(error)
      setPdfMessage(
        error instanceof Error ? error.message : 'PDF upload failed.'
      )
    } finally {
      setPdfLoading(false)
    }
  }

  async function handleIngest() {
    if (!documentText.trim()) {
      setIngestMessage('Please upload or enter document text.')
      return
    }

    try {
      setIngestLoading(true)
      setIngestMessage('Ingesting document...')

      const response = await fetch(`${API_URL}/ingest`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: documentText,
          title: documentTitle.trim() || 'Untitled Document',
          source: 'manual_upload',
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Document ingestion failed')
      }

      setIngestMessage(
        `${data.message}. Stored ${data.stored_chunks} chunks.`
      )
    } catch (error) {
      console.error(error)
      setIngestMessage(
        error instanceof Error ? error.message : 'Document ingestion failed.'
      )
    } finally {
      setIngestLoading(false)
    }
  }

  async function handleAsk() {
    if (!question.trim()) {
      alert('Please enter a question.')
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
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to get answer.')
      }

      setAnswer(data.answer)
      setSources(data.sources || [])
      setMetrics(data.metrics)
      setTokenUsage(data.token_usage)
      setEstimatedCost(data.estimated_cost_usd)
    } catch (error) {
      console.error(error)
      setAnswer(
        error instanceof Error ? error.message : 'Something went wrong.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-icon">R</div>
          <span>Document Intelligence</span>
        </div>
        <span className="header-status">
          <span className="status-dot" />
          Knowledge Assistant
        </span>
      </header>

      <main className="main">
        <div className="hero">
          <span className="eyebrow">RAG ASSISTANT</span>
          <h1>Ask your documents</h1>
          <p>
            Upload your knowledge base and get intelligent answers
            backed by document citations.
          </p>
        </div>

        <div className="dashboard-grid">
          {/* LEFT COLUMN */}
          <div className="left-column">

            <section className="panel question-section">
              <h3>Ask a question</h3>

              <textarea
                className="question-input"
                placeholder="What would you like to know from your documents?"
                rows={3}
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault()
                    handleAsk()
                  }
                }}
              />

              <div className="question-footer">
                <span>Press Enter to ask · Shift + Enter for a new line</span>
                <button onClick={handleAsk} disabled={loading}>
                  {loading ? 'Thinking...' : 'Ask Question →'}
                </button>
              </div>
            </section>

            <section className="panel answer-section">
              <div className="section-heading">
                <h3>Answer</h3>
                {sources.length > 0 && (
                  <span className="source-count">
                    {sources.length} sources
                  </span>
                )}
              </div>

              <div className="answer-content">
                {loading ? (
                  <p className="placeholder-text">Generating your answer...</p>
                ) : (
                  <p>
                    {answer || 'Your generated answer will appear here, based on the passages retrieved from your documents.'}
                  </p>
                )}
              </div>
            </section>

            <section className="panel sources-section">
              <h3>Sources and citations</h3>

              {sources.length > 0 ? (
                <div className="sources-list">
                  {sources.map((source) => (
                    <div className="source-card" key={source.source_id}>
                      <div className="source-title-row">
                        <span className="source-number">
                          [{source.source_id}]
                        </span>

                        <strong>{source.title}</strong>

                        <span className="source-meta">
                          {source.source} · Chunk {source.chunk_index}
                        </span>
                      </div>

                      <p>{source.text}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="placeholder-text">
                  Source passages will appear here after you ask a question.
                </p>
              )}
            </section>

          </div>

          {/* RIGHT COLUMN */}
          <aside className="right-column">

            <section className="panel upload-section">
              <h3>Add your documents</h3>
              <p className="panel-description">
                Choose how you want to add information to your knowledge base.
              </p>

              <div className="upload-tabs">
                <button
                  className={uploadTab === 'pdf' ? 'active-tab' : ''}
                  onClick={() => setUploadTab('pdf')}
                >
                  PDF
                </button>

                <button
                  className={uploadTab === 'txt' ? 'active-tab' : ''}
                  onClick={() => setUploadTab('txt')}
                >
                  TXT File
                </button>

                <button
                  className={uploadTab === 'paste' ? 'active-tab' : ''}
                  onClick={() => setUploadTab('paste')}
                >
                  Paste Text
                </button>
              </div>

              {uploadTab === 'pdf' && (
                <div className="upload-panel">
                  <h4>Upload a PDF document</h4>
                  <p>Select a PDF file to extract and store its content.</p>

                  <label className="file-dropzone">
                    <span className="upload-icon">↑</span>
                    <strong>
                      {selectedPdf ? selectedPdf.name : 'Choose a PDF file'}
                    </strong>
                    <span>PDF documents</span>
                    <input
                      type="file"
                      accept=".pdf,application/pdf"
                      onChange={(event) => {
                        setSelectedPdf(event.target.files?.[0] || null)
                        setPdfMessage('')
                      }}
                    />
                  </label>

                  <button
                    className="upload-button"
                    onClick={handlePdfUpload}
                    disabled={pdfLoading}
                  >
                    {pdfLoading ? 'Processing PDF...' : 'Upload PDF'}
                  </button>

                  {pdfMessage && (
                    <p className="status-message">{pdfMessage}</p>
                  )}
                </div>
              )}

              {uploadTab === 'txt' && (
                <div className="upload-panel">
                  <h4>Upload a TXT document</h4>
                  <p>Select a text file to load its content.</p>

                  <label className="file-dropzone">
                    <span className="upload-icon">↑</span>
                    <strong>
                      {selectedTxt ? selectedTxt.name : 'Choose a TXT file'}
                    </strong>
                    <span>Plain text documents</span>
                    <input
                      type="file"
                      accept=".txt,text/plain"
                      onChange={handleTxtUpload}
                    />
                  </label>

                  <button
                    className="upload-button"
                    onClick={handleIngest}
                    disabled={ingestLoading || !selectedTxt}
                  >
                    {ingestLoading ? 'Ingesting...' : 'Ingest TXT'}
                  </button>

                  {ingestMessage && (
                    <p className="status-message">{ingestMessage}</p>
                  )}
                </div>
              )}

              {uploadTab === 'paste' && (
                <div className="upload-panel">
                  <h4>Paste document text</h4>

                  <input
                    className="document-title-input"
                    type="text"
                    placeholder="Document title"
                    value={documentTitle}
                    onChange={(event) => setDocumentTitle(event.target.value)}
                  />

                  <textarea
                    className="paste-input"
                    placeholder="Paste your document text here..."
                    rows={5}
                    value={documentText}
                    onChange={(event) => {
                      setDocumentText(event.target.value)
                      setSelectedTxt(null)
                    }}
                  />

                  <button
                    className="upload-button"
                    onClick={handleIngest}
                    disabled={ingestLoading}
                  >
                    {ingestLoading ? 'Ingesting...' : 'Ingest Document'}
                  </button>

                  {ingestMessage && (
                    <p className="status-message">{ingestMessage}</p>
                  )}
                </div>
              )}
            </section>

            <section className="panel metrics-section">
              <h3>Performance metrics</h3>
              <p className="panel-description">
                Query performance and token usage.
              </p>

              {metrics && tokenUsage && estimatedCost !== null ? (
                <>
                  <div className="metrics-grid">
                    <div className="metric-card">
                      <span>Retrieval Time</span>
                      <strong>{metrics.retrieval_time_seconds}s</strong>
                    </div>

                    <div className="metric-card">
                      <span>Generation Time</span>
                      <strong>{metrics.generation_time_seconds}s</strong>
                    </div>

                    <div className="metric-card total-time">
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

                    <div className="metric-card cost-card">
                      <span>Estimated Cost</span>
                      <strong>${estimatedCost.toFixed(8)}</strong>
                    </div>
                  </div>
                </>
              ) : (
                <div className="metrics-empty">
                  <span className="metrics-icon">◷</span>
                  <p>Performance metrics will appear after your first question.</p>
                </div>
              )}
            </section>

          </aside>
        </div>
      </main>
    </div>
  )
}

export default App
