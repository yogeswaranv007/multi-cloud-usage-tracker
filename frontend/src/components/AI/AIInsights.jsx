import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function AIInsights() {
  const [anomalies, setAnomalies] = useState([])
  const [suggestions, setSuggestions] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const [a, s] = await Promise.all([
          ApiService.detectAnomalies(24, 'ec2', 0.1).catch(() => []),
          ApiService.getOptimizationSuggestions(10, 'ec2').catch(() => []),
        ])
        setAnomalies(a || [])
        setSuggestions(s || [])
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <div className="text-gray-500">Loading AI insights...</div>

  return (
    <div className="space-y-6">
      <h3 className="text-xl font-semibold">AI Insights</h3>

      <section className="space-y-3">
        <div className="font-semibold">Detected Anomalies ({anomalies.length})</div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {anomalies.map((a, idx) => (
            <div key={idx} className="rounded border bg-white p-4 shadow">
              <div className="flex items-center justify-between">
                <div className="font-medium">{a.metric_name} • {a.resource_id}</div>
                <span className={`px-2 py-0.5 text-xs rounded ${sevPill(a.severity)}`}>{a.severity}</span>
              </div>
              <div className="text-xs text-gray-500 mt-1">{new Date(a.timestamp).toLocaleString()}</div>
              <div className="mt-2 text-sm text-gray-700">Current: {num(a.current_value)} | Pred: {num(a.predicted_value)}</div>
              <div className="mt-1 text-xs text-gray-500">Score: {num(a.anomaly_score)} • Conf: {num(a.confidence)}</div>
            </div>
          ))}
          {anomalies.length === 0 && <div className="text-gray-500">No anomalies detected.</div>}
        </div>
      </section>

      <section className="space-y-3">
        <div className="font-semibold">Cost Optimization Suggestions ({suggestions.length})</div>
        <div className="space-y-3">
          {suggestions.map((s, idx) => (
            <div key={idx} className="rounded border bg-white p-4 shadow">
              <div className="flex items-center justify-between">
                <div className="font-medium">{s.suggestion_type || s.action} • {s.resource_id}</div>
                <span className={`px-2 py-0.5 text-xs rounded ${priorityPill(s.priority)}`}>{s.priority}</span>
              </div>
              <div className="text-sm text-gray-700 mt-1">{s.description || s.recommendation}</div>
              {s.estimated_monthly_savings != null && (
                <div className="text-sm mt-1">Est. Monthly Savings: ${num(s.estimated_monthly_savings)}</div>
              )}
              {s.potential_savings != null && (
                <div className="text-sm mt-1">Potential Savings: ${num(s.potential_savings)}</div>
              )}
            </div>
          ))}
          {suggestions.length === 0 && <div className="text-gray-500">No suggestions available.</div>}
        </div>
      </section>
    </div>
  )
}

function sevPill(sev) {
  const s = (sev || '').toLowerCase()
  if (s === 'critical') return 'bg-rose-100 text-rose-700'
  if (s === 'high') return 'bg-amber-100 text-amber-800'
  if (s === 'medium') return 'bg-yellow-100 text-yellow-800'
  return 'bg-gray-100 text-gray-700'
}

function priorityPill(p) {
  const s = (p || '').toLowerCase()
  if (s === 'high') return 'bg-rose-100 text-rose-700'
  if (s === 'medium') return 'bg-amber-100 text-amber-800'
  return 'bg-gray-100 text-gray-700'
}

function num(n) {
  if (n == null || Number.isNaN(n)) return '-'
  const v = Number(n)
  return Number.isFinite(v) ? v.toFixed(2) : String(n)
}

