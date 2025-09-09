import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function ChaosEngineering() {
  const [tests, setTests] = useState([])
  const [name, setName] = useState('')
  const [resourceId, setResourceId] = useState('')
  const [testType, setTestType] = useState('instance_stop')
  const [probability, setProbability] = useState(0.5)
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const t = await ApiService.getChaosTests().catch(() => [])
      setTests(t || [])
      // fetch recent results
      const r = await fetch('/api/v1/chaos/tests/results').then(r => r.json()).catch(() => [])
      setResults(r || [])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const createTest = async (e) => {
    e.preventDefault()
    const body = {
      test_id: 'new',
      name,
      description: `Created from UI for ${testType}`,
      resource_type: 'ec2',
      resource_id: resourceId,
      test_type: testType,
      probability: Number(probability),
      enabled: true,
      is_active: true
    }
    await fetch('/api/v1/chaos/tests', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
    setName(''); setResourceId(''); setTestType('instance_stop'); setProbability(0.5)
    load()
  }

  const execute = async (testId) => {
    await fetch(`/api/v1/chaos/tests/${testId}/execute`, { method: 'POST' })
    load()
  }

  if (loading) return <div className="text-gray-500">Loading chaos tests...</div>

  return (
    <div className="space-y-6">
      <h3 className="text-xl font-semibold">Chaos Engineering</h3>

      <section className="rounded bg-white border shadow p-4">
        <div className="font-semibold mb-2">Create Test</div>
        <form onSubmit={createTest} className="grid grid-cols-1 md:grid-cols-5 gap-2">
          <input className="border rounded px-2 py-1" placeholder="Name" value={name} onChange={e => setName(e.target.value)} required />
          <input className="border rounded px-2 py-1" placeholder="Resource ID (e.g., i-xxxx)" value={resourceId} onChange={e => setResourceId(e.target.value)} required />
          <select className="border rounded px-2 py-1" value={testType} onChange={e => setTestType(e.target.value)}>
            <option value="instance_stop">instance_stop</option>
            <option value="instance_termination">instance_termination</option>
            <option value="network_latency">network_latency</option>
            <option value="cpu_spike">cpu_spike</option>
            <option value="memory_pressure">memory_pressure</option>
          </select>
          <input className="border rounded px-2 py-1" type="number" min="0.1" max="1" step="0.1" value={probability} onChange={e => setProbability(e.target.value)} />
          <button className="px-3 py-1 rounded bg-gray-900 text-white">Create</button>
        </form>
      </section>

      <section className="rounded bg-white border shadow p-4">
        <div className="font-semibold mb-2">Configured Tests ({tests.length})</div>
        {tests.length === 0 ? (
          <div className="text-gray-500">No chaos tests configured.</div>
        ) : (
          <div className="space-y-2">
            {tests.map(t => (
              <div key={t.test_id} className="flex items-center justify-between border rounded px-3 py-2">
                <div className="text-sm">
                  <div className="font-medium">{t.name} <span className="text-gray-500">({t.test_type})</span></div>
                  <div className="text-xs text-gray-500">{t.resource_id}</div>
                </div>
                <button onClick={() => execute(t.test_id)} className="px-2 py-1 text-xs rounded bg-amber-600 text-white">Execute</button>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="rounded bg-white border shadow p-4">
        <div className="font-semibold mb-2">Recent Results ({results.length})</div>
        {results.length === 0 ? (
          <div className="text-gray-500">No results yet.</div>
        ) : (
          <div className="space-y-2">
            {results.slice(0, 10).map(r => (
              <div key={r.execution_id || `${r.test_id}_${r.execution_time}`} className="text-sm border rounded px-3 py-2">
                <div className="flex items-center justify-between">
                  <div className="font-medium">{r.test_id}</div>
                  <span className={`px-2 py-0.5 text-xs rounded ${r.success ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'}`}>{r.success ? 'success' : 'failed'}</span>
                </div>
                <div className="text-xs text-gray-500">{new Date(r.execution_time).toLocaleString()}</div>
                {r.impact_assessment && <div className="text-xs mt-1">Impact: {r.impact_assessment}</div>}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

