import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function Logs() {
  const [lines, setLines] = useState([])
  const [errLines, setErrLines] = useState([])
  const [q, setQ] = useState('')
  const [searchHits, setSearchHits] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const res = await ApiService.getRecentLogs(200, true)
      setLines(res.main || [])
      setErrLines(res.errors || [])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const doSearch = async (e) => {
    e.preventDefault()
    if (!q) { setSearchHits([]); return }
    const res = await ApiService.searchLogs(q, 200, false)
    setSearchHits(res.hits || [])
  }

  if (loading) return <div className="text-gray-500">Loading logs...</div>

  return (
    <div className="space-y-6">
      <h3 className="text-xl font-semibold">Logs</h3>

      <form onSubmit={doSearch} className="flex gap-2">
        <input value={q} onChange={e => setQ(e.target.value)} placeholder="Search logs..." className="border rounded px-3 py-2 w-full" />
        <button className="px-3 py-2 rounded bg-gray-900 text-white">Search</button>
        <button type="button" onClick={load} className="px-3 py-2 rounded bg-gray-200">Refresh</button>
      </form>

      {searchHits.length > 0 && (
        <div className="rounded border bg-white shadow">
          <div className="px-4 py-2 border-b font-medium">Search Results ({searchHits.length})</div>
          <pre className="p-4 text-xs overflow-auto max-h-64 whitespace-pre-wrap">{searchHits.join('\n')}</pre>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <LogPanel title="Application Log" lines={lines} />
        <LogPanel title="Error Log" lines={errLines} />
      </div>
    </div>
  )
}

function LogPanel({ title, lines }) {
  return (
    <div className="rounded border bg-white shadow">
      <div className="px-4 py-2 border-b font-medium">{title}</div>
      <pre className="p-4 text-xs overflow-auto max-h-96 whitespace-pre-wrap">{(lines || []).join('\n')}</pre>
    </div>
  )
}
















