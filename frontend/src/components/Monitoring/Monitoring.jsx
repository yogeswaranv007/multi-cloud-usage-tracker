import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function Monitoring() {
  const [status, setStatus] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const s = await ApiService.getResourcesStatus()
        setStatus(s)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <div className="text-gray-500">Loading...</div>

  return (
    <div className="space-y-4">
      <h3 className="text-xl font-semibold">Resource Status</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {status.map(r => (
          <div key={r.resource_id} className="rounded border bg-white p-4 shadow">
            <div className="font-medium">{r.resource_id}</div>
            <div className="text-sm text-gray-500">{r.resource_type}</div>
            <div className="mt-2">
              <span className={`px-2 py-1 text-xs rounded ${pill(r.status)}`}>{r.status}</span>
            </div>
            <div className="mt-2 text-xs text-gray-600">Region: {r.region}</div>
          </div>
        ))}
      </div>
    </div>
  )
}

function pill(status) {
  if (status === 'critical') return 'bg-rose-100 text-rose-700'
  if (status === 'warning') return 'bg-amber-100 text-amber-800'
  if (status === 'healthy') return 'bg-emerald-100 text-emerald-700'
  return 'bg-gray-100 text-gray-700'
}

