import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function Dashboard() {
  const [loading, setLoading] = useState(true)
  const [metrics, setMetrics] = useState(null)
  const [cost, setCost] = useState(null)
  const [instances, setInstances] = useState([])

  useEffect(() => {
    const load = async () => {
      try {
        const [m, c, inst] = await Promise.all([
          ApiService.getDashboardMetrics(24),
          ApiService.getCostSummary(30),
          ApiService.getEC2Instances()
        ])
        setMetrics(m)
        setCost(c)
        setInstances(inst)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <div className="text-gray-500">Loading dashboard...</div>

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard title="Resources" value={metrics?.total_resources ?? 0} />
        <StatCard title="Running" value={metrics?.running_resources ?? 0} />
        <StatCard title="Stopped" value={metrics?.stopped_resources ?? 0} />
        <StatCard title="Total Cost (30d)" value={`$${(cost?.total_cost ?? 0).toFixed(2)}`} />
      </div>

      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="CPU Utilization (avg)">
          <div className="text-3xl font-semibold">
            {Math.round(metrics?.avg_cpu_utilization ?? 0)}%
          </div>
          <div className="text-sm text-gray-500 mt-1">Across running instances</div>
        </Card>

        <Card title="Instance Types">
          <div className="space-y-2">
            {Object.keys(metrics?.resource_distribution ?? {}).length === 0 && (
              <div className="text-gray-500 text-sm">No data available.</div>
            )}
            {Object.entries(metrics?.resource_distribution ?? {}).map(([type, count]) => (
              <div key={type} className="flex items-center justify-between text-sm">
                <span className="text-gray-700">{type}</span>
                <span className="px-2 py-0.5 rounded bg-gray-200 text-gray-800">{count}</span>
              </div>
            ))}
          </div>
        </Card>
      </section>

      <Card title="Recent Instances">
        <div className="overflow-x-auto">
          <table className="min-w-full text-sm">
            <thead>
              <tr className="text-left text-gray-600">
                <th className="py-2 pr-4">ID</th>
                <th className="py-2 pr-4">Type</th>
                <th className="py-2 pr-4">State</th>
                <th className="py-2 pr-4">AZ</th>
              </tr>
            </thead>
            <tbody>
              {instances.length === 0 && (
                <tr>
                  <td colSpan="4" className="py-4 text-center text-gray-500">No instances found.</td>
                </tr>
              )}
              {instances.slice(0, 8).map(i => (
                <tr key={i.instance_id} className="border-t">
                  <td className="py-2 pr-4">{i.instance_id}</td>
                  <td className="py-2 pr-4">{i.instance_type}</td>
                  <td className="py-2 pr-4 capitalize">{typeof i.state === 'string' ? i.state : i.state?.value}</td>
                  <td className="py-2 pr-4">{i.availability_zone}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
      <Card title="Cost Trend (last 30d)">
        <MiniBar values={(cost?.cost_trend?.daily || []).slice(-14)} />
        <div className="text-xs text-gray-500 mt-1">Trend: {cost?.cost_trend?.trend || 'n/a'} ({cost?.cost_trend?.change_percentage ?? 0}%)</div>
      </Card>
    </div>
  )
}

function StatCard({ title, value }) {
  return (
    <div className="rounded-lg bg-white p-4 shadow border">
      <div className="text-gray-500 text-sm">{title}</div>
      <div className="text-2xl font-semibold mt-1">{value}</div>
    </div>
  )
}

function Card({ title, children }) {
  return (
    <div className="rounded-lg bg-white p-4 shadow border">
      <div className="text-gray-800 font-semibold mb-2">{title}</div>
      {children}
    </div>
  )
}

function MiniBar({ values = [] }) {
  if (!values || values.length === 0) return <div className="text-gray-500 text-sm">No data available.</div>
  const max = Math.max(...values)
  return (
    <div className="flex items-end gap-1 h-16">
      {values.map((v, i) => {
        const h = max > 0 ? Math.max(2, Math.round((v / max) * 60)) : 2
        return <div key={i} className="bg-emerald-500 w-2" style={{ height: `${h}px` }} />
      })}
    </div>
  )
}

