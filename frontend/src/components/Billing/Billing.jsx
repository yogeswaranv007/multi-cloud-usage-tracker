import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function Billing() {
  const [summary, setSummary] = useState(null)
  useEffect(() => { ApiService.getCostSummary(30).then(setSummary).catch(() => setSummary(null)) }, [])
  if (!summary) return <div className="text-gray-500">Loading costs...</div>
  return (
    <div className="space-y-6">
      <div className="rounded bg-white border shadow p-4">
        <div className="text-gray-700">Total Cost (30 days)</div>
        <div className="text-3xl font-semibold">${summary.total_cost.toFixed(2)}</div>
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Top Service">
          <div className="text-lg">{summary.top_service.name}</div>
          <div className="text-gray-600">${summary.top_service.cost.toFixed(2)} ({summary.top_service.percentage}%)</div>
        </Card>
        <Card title="Top Region">
          <div className="text-lg">{summary.top_region.name}</div>
          <div className="text-gray-600">${summary.top_region.cost.toFixed(2)} ({summary.top_region.percentage}%)</div>
        </Card>
      </div>
    </div>
  )
}

function Card({ title, children }) {
  return (
    <div className="rounded bg-white border shadow p-4">
      <div className="font-semibold mb-2">{title}</div>
      {children}
    </div>
  )
}

