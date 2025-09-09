import React, { useEffect, useState } from 'react'
import ApiService from '../../services/ApiService'

export default function Alerts() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const data = await ApiService.getAlerts()
      setAlerts(data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const acknowledge = async (id) => {
    await ApiService.acknowledgeAlert(id)
    load()
  }

  if (loading) return <div className="text-gray-500">Loading alerts...</div>

  return (
    <div className="space-y-4">
      <h3 className="text-xl font-semibold">Active Alerts</h3>
      <div className="rounded bg-white border shadow overflow-hidden">
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="p-3 text-left">ID</th>
              <th className="p-3 text-left">Type</th>
              <th className="p-3 text-left">Severity</th>
              <th className="p-3 text-left">Message</th>
              <th className="p-3 text-left">Time</th>
              <th className="p-3"></th>
            </tr>
          </thead>
          <tbody>
            {alerts.map(a => (
              <tr key={a.alert_id} className="border-t">
                <td className="p-3">{a.alert_id}</td>
                <td className="p-3">{a.alert_type}</td>
                <td className="p-3 capitalize">{a.severity}</td>
                <td className="p-3">{a.message}</td>
                <td className="p-3">{new Date(a.timestamp).toLocaleString()}</td>
                <td className="p-3 text-right">
                  <button onClick={() => acknowledge(a.alert_id)} className="px-2 py-1 text-xs rounded bg-blue-600 text-white">
                    Acknowledge
                  </button>
                </td>
              </tr>
            ))}
            {alerts.length === 0 && (
              <tr><td className="p-3 text-center text-gray-500" colSpan="6">No active alerts</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

