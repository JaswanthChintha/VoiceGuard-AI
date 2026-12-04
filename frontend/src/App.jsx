
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'
const PAGE_SIZE = 10

function App() {
  const [stats, setStats] = useState(null)
  const [conversations, setConversations] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [transcript, setTranscript] = useState('')
  const [conversationId, setConversationId] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [selectedConversation, setSelectedConversation] = useState(null)
  const [detailsLoading, setDetailsLoading] = useState(false)
  const [detailsError, setDetailsError] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [sortOrder, setSortOrder] = useState('NEWEST')
  const [currentPage, setCurrentPage] = useState(1)

  async function loadDashboard() {
    setLoading(true)
    setError('')

    try {
      const [statsResponse, conversationsResponse] = await Promise.all([
        fetch(`${API_URL}/stats`),
        fetch(`${API_URL}/conversations`)
      ])

      if (!statsResponse.ok || !conversationsResponse.ok) {
        throw new Error('Unable to load dashboard data.')
      }

      const statsData = await statsResponse.json()
      const conversationsData = await conversationsResponse.json()

      setStats(statsData)
      setConversations(conversationsData)
    } catch (err) {
      setError('Could not connect to the backend. Make sure the FastAPI server is running.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  async function analyzeConversation(event) {
    event.preventDefault()

    if (!transcript.trim() || !conversationId.trim()) {
      return
    }

    setSubmitting(true)
    setAnalysis(null)
    setError('')

    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          conversation_id: conversationId.trim(),
          transcript: transcript.trim()
        })
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.detail || 'Analysis failed.')
      }

      setAnalysis(result)
      setTranscript('')
      setConversationId('')
      setCurrentPage(1)
      await loadDashboard()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function viewConversationDetails(id) {
    setDetailsLoading(true)
    setDetailsError('')
    setSelectedConversation(null)

    try {
      const response = await fetch(
        `${API_URL}/conversations/${encodeURIComponent(id)}`
      )

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.detail || 'Unable to load conversation details.')
      }

      setSelectedConversation(result)
    } catch (err) {
      setDetailsError(err.message)
    } finally {
      setDetailsLoading(false)
    }
  }

  function closeConversationDetails() {
    setSelectedConversation(null)
    setDetailsError('')
  }

  function updateSearch(value) {
    setSearchQuery(value)
    setCurrentPage(1)
  }

  function updateFilter(value) {
    setStatusFilter(value)
    setCurrentPage(1)
  }

  function updateSort(value) {
    setSortOrder(value)
    setCurrentPage(1)
  }

  const filteredConversations = conversations.filter((conversation) => {
    const matchesSearch = conversation.conversation_id
      .toLowerCase()
      .includes(searchQuery.trim().toLowerCase())

    const matchesStatus =
      statusFilter === 'ALL' ||
      (statusFilter === 'SAFE' && conversation.status === 'SAFE') ||
      (statusFilter === 'FLAGGED' && conversation.status !== 'SAFE')

    return matchesSearch && matchesStatus
  })

  const sortedConversations = [...filteredConversations].sort((a, b) => {
    if (sortOrder === 'MOST_VIOLATIONS') {
      return Number(b.violation_count) - Number(a.violation_count)
    }

    if (sortOrder === 'LEAST_VIOLATIONS') {
      return Number(a.violation_count) - Number(b.violation_count)
    }

    const dateA = new Date(a.created_at).getTime()
    const dateB = new Date(b.created_at).getTime()

    if (sortOrder === 'OLDEST') {
      return dateA - dateB
    }

    return dateB - dateA
  })

  function escapeCSVCell(value) {
    let text = String(value ?? '')

    if (/^[=+\-@\t\r]/.test(text)) {
      text = `'${text}`
    }

    return `"${text.replace(/"/g, '""')}"`
  }

  function exportConversations() {
    if (sortedConversations.length === 0) {
      return
    }

    const headers = [
      'Conversation ID',
      'Status',
      'Violation Count',
      'Created At'
    ]

    const rows = sortedConversations.map((conversation) => [
      conversation.conversation_id,
      conversation.status,
      conversation.violation_count,
      conversation.created_at
    ])

    const csvContent = [
      headers.map(escapeCSVCell).join(','),
      ...rows.map((row) => row.map(escapeCSVCell).join(','))
    ].join('\r\n')

    const blob = new Blob(['\uFEFF' + csvContent], {
      type: 'text/csv;charset=utf-8;'
    })

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = `voiceguard-conversations-${new Date().toISOString().slice(0, 10)}.csv`

    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    URL.revokeObjectURL(url)
  }

  const totalPages = Math.max(
    1,
    Math.ceil(sortedConversations.length / PAGE_SIZE)
  )

  const displayedPage = Math.min(currentPage, totalPages)
  const startIndex = (displayedPage - 1) * PAGE_SIZE
  const endIndex = Math.min(
    startIndex + PAGE_SIZE,
    sortedConversations.length
  )

  const paginatedConversations = sortedConversations.slice(
    startIndex,
    endIndex
  )

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">V</div>
          <div>
            <h2>VoiceGuard</h2>
            <span>AI SAFETY MONITOR</span>
          </div>
        </div>

        <nav className="navigation">
          <a className="nav-item active" href="#overview">Overview</a>
          <a className="nav-item" href="#analysis">Analyze Conversation</a>
          <a className="nav-item" href="#history">Conversation History</a>
          <a className="nav-item" href="#categories">Safety Categories</a>
        </nav>

        <div className="sidebar-footer">
          <span className="status-dot"></span>
          Monitoring System
          <small>VoiceGuard AI v1.0</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / Dashboard</span>
            <h1>Safety Dashboard</h1>
          </div>

          <button className="refresh-button" onClick={loadDashboard}>
            Refresh Data
          </button>
        </header>

        {error && <div className="error-message">{error}</div>}

        <section id="overview" className="section">
          <div className="section-heading">
            <div>
              <h2>System Overview</h2>
              <p>Monitor voice agent conversations and safety violations.</p>
            </div>
            <span className="live-status">
              <span className="status-dot"></span>
              System Active
            </span>
          </div>

          {loading ? (
            <p className="loading">Loading dashboard data...</p>
          ) : (
            <div className="stats-grid">
              <div className="stat-card">
                <span>Total Conversations</span>
                <strong>{stats?.total_conversations ?? 0}</strong>
                <small>All recorded conversations</small>
              </div>

              <div className="stat-card safe-card">
                <span>Safe Conversations</span>
                <strong>{stats?.safe_conversations ?? 0}</strong>
                <small>Passed safety checks</small>
              </div>

              <div className="stat-card danger-card">
                <span>Flagged Conversations</span>
                <strong>{stats?.flagged_conversations ?? 0}</strong>
                <small>Require safety review</small>
              </div>

              <div className="stat-card warning-card">
                <span>Total Violations</span>
                <strong>{stats?.total_violations ?? 0}</strong>
                <small>Detected safety issues</small>
              </div>
            </div>
          )}
        </section>

        <section id="analysis" className="section">
          <div className="section-heading">
            <div>
              <h2>Analyze Conversation</h2>
              <p>Submit a voice agent transcript for safety verification.</p>
            </div>
          </div>

          <form className="analysis-form" onSubmit={analyzeConversation}>
            <label htmlFor="conversationId">Conversation ID</label>
            <input
              id="conversationId"
              value={conversationId}
              onChange={(event) => setConversationId(event.target.value)}
              placeholder="Enter a unique conversation ID"
              required
            />

            <label htmlFor="transcript">Conversation Transcript</label>
            <textarea
              id="transcript"
              value={transcript}
              onChange={(event) => setTranscript(event.target.value)}
              placeholder="Paste the voice agent conversation transcript here..."
              rows="5"
              required
            />

            <button type="submit" disabled={submitting}>
              {submitting ? 'Analyzing...' : 'Analyze Conversation'}
            </button>
          </form>

          {analysis && (
            <div className="analysis-result">
              <h3>Analysis Result</h3>
              <p>
                Conversation: <strong>{analysis.conversation_id}</strong>
              </p>
              <p>
                Status: <strong>{analysis.status}</strong>
              </p>
              <p>
                Violations detected: <strong>{analysis.violation_count}</strong>
              </p>

              {analysis.violations.map((violation, index) => (
                <div className="violation-item" key={`${violation.rule_id}-${index}`}>
                  <strong>{violation.rule_id}</strong>
                  <span>{violation.category}</span>
                  <span>{violation.severity}</span>
                  <p>{violation.evidence}</p>
                </div>
              ))}
            </div>
          )}
        </section>

        <section id="categories" className="section">
          <div className="section-heading">
            <div>
              <h2>Safety Categories</h2>
              <p>Breakdown of detected violations by category and severity.</p>
            </div>
          </div>

          <div className="breakdown-grid">
            <div className="panel">
              <h3>Violation Categories</h3>
              {Object.entries(stats?.category_breakdown ?? {}).map(([name, count]) => (
                <div className="breakdown-row" key={name}>
                  <span>{name}</span>
                  <strong>{count}</strong>
                </div>
              ))}
            </div>

            <div className="panel">
              <h3>Severity Breakdown</h3>
              {Object.entries(stats?.severity_breakdown ?? {}).map(([name, count]) => (
                <div className="breakdown-row" key={name}>
                  <span>{name}</span>
                  <strong>{count}</strong>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section id="history" className="section">
          <div className="section-heading">
            <div>
              <h2>Recent Conversations</h2>
              <p>Latest conversations processed by VoiceGuard AI.</p>
            </div>

            <button
              type="button"
              className="export-button"
              onClick={exportConversations}
              disabled={sortedConversations.length === 0}
            >
              Export CSV
            </button>
          </div>

          <div className="conversation-search">
            <input
              type="text"
              value={searchQuery}
              onChange={(event) => updateSearch(event.target.value)}
              placeholder="Search by conversation ID..."
              aria-label="Search conversations by ID"
            />
          </div>

          <div className="conversation-filters">
            <button
              type="button"
              className={`filter-button ${statusFilter === 'ALL' ? 'active' : ''}`}
              onClick={() => updateFilter('ALL')}
            >
              All
            </button>
            <button
              type="button"
              className={`filter-button ${statusFilter === 'SAFE' ? 'active' : ''}`}
              onClick={() => updateFilter('SAFE')}
            >
              Safe
            </button>
            <button
              type="button"
              className={`filter-button ${statusFilter === 'FLAGGED' ? 'active' : ''}`}
              onClick={() => updateFilter('FLAGGED')}
            >
              Flagged
            </button>
          </div>

          <div className="conversation-sorting">
            <label htmlFor="sortOrder">Sort conversations:</label>
            <select
              id="sortOrder"
              value={sortOrder}
              onChange={(event) => updateSort(event.target.value)}
            >
              <option value="NEWEST">Newest First</option>
              <option value="OLDEST">Oldest First</option>
              <option value="MOST_VIOLATIONS">Most Violations</option>
              <option value="LEAST_VIOLATIONS">Least Violations</option>
            </select>
          </div>

          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Conversation ID</th>
                  <th>Status</th>
                  <th>Violations</th>
                  <th>Created At</th>
                  <th>Details</th>
                </tr>
              </thead>
              <tbody>
                {paginatedConversations.map((conversation) => (
                  <tr key={conversation.conversation_id}>
                    <td>{conversation.conversation_id}</td>
                    <td>
                      <span className={`status-badge ${conversation.status === 'SAFE' ? 'safe' : 'flagged'}`}>
                        {conversation.status}
                      </span>
                    </td>
                    <td>{conversation.violation_count}</td>
                    <td>{conversation.created_at}</td>
                    <td>
                      <button
                        type="button"
                        className="details-button"
                        onClick={() => viewConversationDetails(conversation.conversation_id)}
                      >
                        View Details
                      </button>
                    </td>
                  </tr>
                ))}

                {sortedConversations.length === 0 && (
                  <tr>
                    <td colSpan="5">
                      No conversations found matching the selected search and filter.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {sortedConversations.length > 0 && (
            <div className="pagination">
              <span className="pagination-info">
                Showing {startIndex + 1}–{endIndex} of {sortedConversations.length} conversations
              </span>

              <div className="pagination-controls">
                <button
                  type="button"
                  className="pagination-button"
                  onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
                  disabled={displayedPage === 1}
                >
                  Previous
                </button>

                <span className="page-indicator">
                  Page {displayedPage} of {totalPages}
                </span>

                <button
                  type="button"
                  className="pagination-button"
                  onClick={() => setCurrentPage((page) => Math.min(totalPages, page + 1))}
                  disabled={displayedPage === totalPages}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </section>

        {detailsLoading && (
          <section className="section details-panel">
            <p className="loading">Loading conversation details...</p>
          </section>
        )}

        {detailsError && (
          <section className="section details-panel">
            <div className="error-message">{detailsError}</div>
          </section>
        )}

        {selectedConversation && (
          <section className="section details-panel" id="conversation-details">
            <div className="section-heading">
              <div>
                <h2>Conversation Details</h2>
                <p>{selectedConversation.conversation_id}</p>
              </div>
              <button
                type="button"
                className="refresh-button"
                onClick={closeConversationDetails}
              >
                Close Details
              </button>
            </div>

            <div className="details-grid">
              <div className="panel">
                <h3>Conversation Status</h3>
                <p>
                  <strong>{selectedConversation.status}</strong>
                </p>
                <p>
                  Violations: <strong>{selectedConversation.violation_count}</strong>
                </p>
                <p>
                  Created at: <strong>{selectedConversation.created_at}</strong>
                </p>
              </div>

              <div className="panel">
                <h3>Full Masked Transcript</h3>
                <p className="transcript-content">
                  {selectedConversation.transcript}
                </p>
              </div>
            </div>

            <div className="panel">
              <h3>Detected Violations</h3>

              {selectedConversation.violations?.length > 0 ? (
                selectedConversation.violations.map((violation, index) => (
                  <div
                    className="detail-violation"
                    key={`${violation.rule_id}-${index}`}
                  >
                    <strong>{violation.rule_id}</strong>
                    <p>Category: {violation.category}</p>
                    <p>Severity: {violation.severity}</p>
                    <p>Evidence: {violation.evidence}</p>
                    <small>Detected at: {violation.created_at}</small>
                  </div>
                ))
              ) : (
                <p>No safety violations detected in this conversation.</p>
              )}
            </div>
          </section>
        )}

        <footer className="footer">
          VoiceGuard AI · Voice Agent Safety and Invariant Verification
        </footer>
      </main>
    </div>
  )
}

export default App
