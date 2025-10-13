import React, { useEffect, useState, useRef } from 'react'
import { 
  Terminal, 
  Search, 
  RefreshCw, 
  Download, 
  Filter, 
  Eye, 
  EyeOff,
  AlertTriangle,
  Info,
  AlertCircle,
  CheckCircle,
  XCircle,
  Clock,
  Settings,
  Maximize2,
  Minimize2,
  Play,
  Pause,
  Trash2,
  Copy,
  FileText,
  Activity,
  Zap
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function Logs() {
  const [lines, setLines] = useState([])
  const [errLines, setErrLines] = useState([])
  const [q, setQ] = useState('')
  const [searchHits, setSearchHits] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [autoRefresh, setAutoRefresh] = useState(false)
  const [refreshInterval, setRefreshInterval] = useState(5)
  const [logLevel, setLogLevel] = useState('all')
  const [searchTerm, setSearchTerm] = useState('')
  const [showTimestamps, setShowTimestamps] = useState(true)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [selectedTab, setSelectedTab] = useState('main')
  const intervalRef = useRef(null)
  const logContainerRef = useRef(null)

  const load = async () => {
    try {
      setError(null) // Clear previous errors
      console.log('🔍 Loading logs...')
      const res = await ApiService.getRecentLogs(200, true)
      console.log('📋 Received logs response:', res)
      setLines(res.application_logs || [])
      setErrLines(res.error_logs || [])
      console.log('✅ Logs loaded:', { appLogs: res.application_logs?.length, errLogs: res.error_logs?.length })
    } catch (error) {
      console.error('❌ Failed to load logs:', error)
      setError(error.message || 'Failed to connect to backend')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { 
    load() 
  }, [])

  useEffect(() => {
    if (autoRefresh) {
      intervalRef.current = setInterval(load, refreshInterval * 1000)
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
        intervalRef.current = null
      }
    }
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
      }
    }
  }, [autoRefresh, refreshInterval])

  const doSearch = async (e) => {
    e.preventDefault()
    if (!q) { 
      setSearchHits([])
      return 
    }
    try {
      console.log('🔍 Searching logs for:', q)
      const res = await ApiService.searchLogs(q, 200, false)
      console.log('🔍 Search response:', res)
      setSearchHits(res.results?.map(r => r.content) || [])
    } catch (error) {
      console.error('❌ Search failed:', error)
      // Provide fallback search results
      const allLogs = [...lines, ...errLines]
      const filteredLogs = allLogs.filter(line => 
        line.toLowerCase().includes(q.toLowerCase())
      )
      setSearchHits(filteredLogs)
    }
  }

  const exportLogs = () => {
    const currentLogs = selectedTab === 'main' ? lines : selectedTab === 'errors' ? errLines : searchHits
    const content = currentLogs.join('\n')
    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${selectedTab}-logs-${new Date().toISOString().split('T')[0]}.txt`
    a.click()
    URL.revokeObjectURL(url)
  }

  const copyToClipboard = async () => {
    const currentLogs = selectedTab === 'main' ? lines : selectedTab === 'errors' ? errLines : searchHits
    try {
      await navigator.clipboard.writeText(currentLogs.join('\n'))
      // You could add a toast notification here
    } catch (error) {
      console.error('Failed to copy logs:', error)
    }
  }

  const clearLogs = () => {
    if (selectedTab === 'main') setLines([])
    else if (selectedTab === 'errors') setErrLines([])
    else setSearchHits([])
  }

  const getLogStats = () => {
    const allLogs = [...lines, ...errLines]
    const stats = {
      total: allLogs.length,
      errors: errLines.length,
      warnings: allLogs.filter(line => line.toLowerCase().includes('warn')).length,
      info: allLogs.filter(line => line.toLowerCase().includes('info')).length
    }
    return stats
  }

  const filterLogs = (logs) => {
    let filtered = logs

    // Filter by log level
    if (logLevel !== 'all') {
      filtered = filtered.filter(line => {
        const lower = line.toLowerCase()
        switch (logLevel) {
          case 'error': return lower.includes('error') || lower.includes('err')
          case 'warn': return lower.includes('warn')
          case 'info': return lower.includes('info')
          case 'debug': return lower.includes('debug')
          default: return true
        }
      })
    }

    // Filter by search term
    if (searchTerm) {
      filtered = filtered.filter(line => 
        line.toLowerCase().includes(searchTerm.toLowerCase())
      )
    }

    return filtered
  }

  const formatLogLine = (line, index) => {
    if (!line) return null

    const logLevel = getLogLevelFromLine(line)
    const timestamp = extractTimestamp(line)
    const message = showTimestamps ? line : line.replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}.\d{3}Z\s*/, '')

    return (
      <LogLine 
        key={index}
        line={message}
        level={logLevel}
        timestamp={timestamp}
        showTimestamps={showTimestamps}
        searchTerm={searchTerm}
      />
    )
  }

  const stats = getLogStats()

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <Terminal className="w-12 h-12 text-blue-600 animate-pulse mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading logs...</p>
        </div>
      </div>
    )
  }

  return (
    <div className={`space-y-6 ${isFullscreen ? 'fixed inset-0 z-50 bg-white p-6 overflow-auto' : ''}`}>
      {/* Header */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              <div className="p-2 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border border-blue-100">
                <Terminal className="w-6 h-6 text-blue-600" />
              </div>
              System Logs
            </h2>
            <p className="text-gray-600 mt-1">Real-time application and error logs</p>
          </div>
          
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setAutoRefresh(!autoRefresh)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
                autoRefresh 
                  ? 'bg-green-600 text-white hover:bg-green-700' 
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              {autoRefresh ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
              Auto Refresh
            </button>
            
            <button
              onClick={() => setIsFullscreen(!isFullscreen)}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              {isFullscreen ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
              {isFullscreen ? 'Exit' : 'Fullscreen'}
            </button>
          </div>
        </div>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <LogStatCard title="Total Logs" value={stats.total} icon={FileText} color="blue" />
          <LogStatCard title="Errors" value={stats.errors} icon={XCircle} color="red" />
          <LogStatCard title="Warnings" value={stats.warnings} icon={AlertTriangle} color="yellow" />
          <LogStatCard title="Info" value={stats.info} icon={Info} color="green" />
        </div>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Search */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Search className="w-5 h-5 text-blue-600" />
              Log Search
            </h3>
            <form onSubmit={doSearch} className="space-y-3">
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input 
                    value={q} 
                    onChange={e => setQ(e.target.value)} 
                    placeholder="Search in logs..." 
                    className="w-full pl-10 pr-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
                  />
                </div>
                <button 
                  type="submit"
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  Search
                </button>
              </div>
            </form>
          </div>

          {/* Filters */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Filter className="w-5 h-5 text-purple-600" />
              Filters & Settings
            </h3>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm text-gray-600 mb-1">Log Level</label>
                <select
                  value={logLevel}
                  onChange={(e) => setLogLevel(e.target.value)}
                  className="w-full px-3 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 bg-blue-50 text-gray-900"
                >
                  <option value="all">All Levels</option>
                  <option value="error">Errors Only</option>
                  <option value="warn">Warnings</option>
                  <option value="info">Info</option>
                  <option value="debug">Debug</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm text-gray-600 mb-1">Filter Text</label>
                <input
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  placeholder="Filter lines..."
                  className="w-full px-3 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
                />
              </div>
            </div>
            
            <div className="flex items-center justify-between mt-3">
              <button
                onClick={() => setShowTimestamps(!showTimestamps)}
                className="flex items-center gap-2 text-sm text-gray-600 hover:text-gray-900"
              >
                {showTimestamps ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
                {showTimestamps ? 'Hide' : 'Show'} Timestamps
              </button>
              
              {autoRefresh && (
                <select
                  value={refreshInterval}
                  onChange={(e) => setRefreshInterval(Number(e.target.value))}
                  className="text-sm px-2 py-1 border border-blue-200 rounded bg-blue-50 text-gray-900"
                >
                  <option value={1}>1s</option>
                  <option value={5}>5s</option>
                  <option value={10}>10s</option>
                  <option value={30}>30s</option>
                </select>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Search Results */}
      {searchHits.length > 0 && (
        <div className="bg-white rounded-2xl shadow-lg border border-gray-100">
          <div className="flex items-center justify-between p-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Search className="w-5 h-5 text-blue-600" />
              Search Results ({searchHits.length})
            </h3>
            <button
              onClick={() => setSelectedTab('search')}
              className="text-sm text-blue-600 hover:text-blue-700"
            >
              View in Terminal
            </button>
          </div>
          <div className="p-4">
            <div className="bg-gray-50 rounded-lg p-4 max-h-64 overflow-auto border border-gray-200">
              <pre className="text-gray-700 text-sm font-mono whitespace-pre-wrap">
                {searchHits.join('\n')}
              </pre>
            </div>
          </div>
        </div>
      )}

      {/* Log Viewer */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100">
        {/* Tab Navigation */}
        <div className="flex items-center justify-between border-b border-gray-200">
          <div className="flex">
            <TabButton
              active={selectedTab === 'main'}
              onClick={() => setSelectedTab('main')}
              icon={Activity}
              label="Application Logs"
              count={filterLogs(lines).length}
            />
            <TabButton
              active={selectedTab === 'errors'}
              onClick={() => setSelectedTab('errors')}
              icon={AlertTriangle}
              label="Error Logs"
              count={filterLogs(errLines).length}
              color="red"
            />
            {searchHits.length > 0 && (
              <TabButton
                active={selectedTab === 'search'}
                onClick={() => setSelectedTab('search')}
                icon={Search}
                label="Search Results"
                count={searchHits.length}
                color="blue"
              />
            )}
          </div>
          
          <div className="flex items-center gap-2 p-2">
            <button
              onClick={load}
              className="flex items-center gap-1 px-3 py-1 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded"
            >
              <RefreshCw className="w-4 h-4" />
              Refresh
            </button>
            <button
              onClick={copyToClipboard}
              className="flex items-center gap-1 px-3 py-1 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded"
            >
              <Copy className="w-4 h-4" />
              Copy
            </button>
            <button
              onClick={exportLogs}
              className="flex items-center gap-1 px-3 py-1 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded"
            >
              <Download className="w-4 h-4" />
              Export
            </button>
            <button
              onClick={clearLogs}
              className="flex items-center gap-1 px-3 py-1 text-sm text-red-600 hover:text-red-700 hover:bg-red-50 rounded"
            >
              <Trash2 className="w-4 h-4" />
              Clear
            </button>
          </div>
        </div>

        {/* Terminal Display */}
        <div className="bg-gray-50 rounded-b-2xl border-t border-gray-200">
          <div className="flex items-center justify-between px-4 py-3 bg-gradient-to-r from-slate-50 to-gray-100 border-b border-gray-200">
            <div className="flex items-center gap-3">
              <div className="flex gap-1">
                <div className="w-3 h-3 bg-red-400 rounded-full opacity-70"></div>
                <div className="w-3 h-3 bg-amber-400 rounded-full opacity-70"></div>
                <div className="w-3 h-3 bg-emerald-400 rounded-full opacity-70"></div>
              </div>
              <span className="text-gray-600 text-sm font-medium">
                {selectedTab === 'main' ? 'Application Logs' : selectedTab === 'errors' ? 'Error Logs' : 'Search Results'}
              </span>
            </div>
            <div className="flex items-center gap-2 text-xs text-gray-500">
              <Clock className="w-3 h-3" />
              {autoRefresh ? `Auto-refresh: ${refreshInterval}s` : 'Manual refresh'}
            </div>
          </div>
          
          <div 
            ref={logContainerRef}
            className="p-4 max-h-96 overflow-auto font-mono text-sm bg-white"
          >
            {(() => {
              const currentLogs = selectedTab === 'main' 
                ? filterLogs(lines) 
                : selectedTab === 'errors' 
                ? filterLogs(errLines) 
                : searchHits
              
              if (currentLogs.length === 0) {
                return (
                  <div className="text-center py-12 text-gray-400">
                    <Terminal className="w-12 h-12 mx-auto mb-4 opacity-50" />
                    <p className="text-gray-500">No logs to display</p>
                    {selectedTab !== 'search' && (
                      <p className="text-sm text-gray-400">Logs will appear here as they are generated</p>
                    )}
                  </div>
                )
              }
              
              return currentLogs.map((line, index) => formatLogLine(line, index))
            })()}
          </div>
        </div>
      </div>
    </div>
  )
}

function LogStatCard({ title, value, icon: Icon, color }) {
  const colorClasses = {
    red: 'bg-red-50 text-red-600',
    yellow: 'bg-yellow-50 text-yellow-600',
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600'
  }

  return (
    <div className="bg-gray-50 rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <div className={`p-2 rounded-lg ${colorClasses[color]}`}>
          <Icon className="w-4 h-4" />
        </div>
      </div>
      <div>
        <div className="text-2xl font-bold text-gray-900">{value}</div>
        <div className="text-sm text-gray-600">{title}</div>
      </div>
    </div>
  )
}

function TabButton({ active, onClick, icon: Icon, label, count, color = 'gray' }) {
  const activeClass = active 
    ? color === 'red' 
      ? 'border-red-500 text-red-600 bg-red-50' 
      : color === 'blue'
      ? 'border-blue-500 text-blue-600 bg-blue-50'
      : 'border-gray-900 text-gray-900 bg-gray-50'
    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'

  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2 px-4 py-3 border-b-2 font-medium text-sm transition-colors ${activeClass}`}
    >
      <Icon className="w-4 h-4" />
      {label}
      {count !== undefined && (
        <span className="bg-gray-200 text-gray-700 px-2 py-1 rounded-full text-xs">
          {count}
        </span>
      )}
    </button>
  )
}

function LogLine({ line, level, timestamp, showTimestamps, searchTerm }) {
  const levelConfig = {
    error: { color: 'text-red-600', prefix: '❌', bg: 'hover:bg-red-50' },
    warn: { color: 'text-amber-600', prefix: '⚠️', bg: 'hover:bg-amber-50' },
    info: { color: 'text-blue-600', prefix: 'ℹ️', bg: 'hover:bg-blue-50' },
    debug: { color: 'text-purple-600', prefix: '🔍', bg: 'hover:bg-purple-50' },
    default: { color: 'text-gray-700', prefix: '▶', bg: 'hover:bg-gray-50' }
  }

  const config = levelConfig[level] || levelConfig.default

  // Highlight search terms
  const highlightText = (text, term) => {
    if (!term) return text
    const parts = text.split(new RegExp(`(${term})`, 'gi'))
    return parts.map((part, index) => 
      part.toLowerCase() === term.toLowerCase() 
        ? <span key={index} className="bg-yellow-200 text-gray-900 px-1 rounded">{part}</span>
        : part
    )
  }

  return (
    <div className={`flex items-start gap-2 py-2 px-2 rounded-lg transition-colors ${config.bg} border-l-2 border-transparent hover:border-gray-200`}>
      <span className="text-xs mt-1 opacity-70">{config.prefix}</span>
      <div className="flex-1 min-w-0">
        <span className={`${config.color} whitespace-pre-wrap break-words text-sm`}>
          {highlightText(line, searchTerm)}
        </span>
      </div>
    </div>
  )
}

function getLogLevelFromLine(line) {
  const lower = line.toLowerCase()
  if (lower.includes('error') || lower.includes('err')) return 'error'
  if (lower.includes('warn')) return 'warn'
  if (lower.includes('info')) return 'info'
  if (lower.includes('debug')) return 'debug'
  return 'default'
}

function extractTimestamp(line) {
  const timestampMatch = line.match(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}.\d{3}Z/)
  return timestampMatch ? timestampMatch[0] : null
}