import React, { useState, useEffect } from 'react'
import ApiService from '../../services/ApiService'

const DetailedMonitoring = () => {
  const [instances, setInstances] = useState([])
  const [selectedInstance, setSelectedInstance] = useState(null)
  const [metrics, setMetrics] = useState(null)
  const [loading, setLoading] = useState(false)
  const [timeRange, setTimeRange] = useState(24)

  useEffect(() => {
    loadInstances()
  }, [])

  useEffect(() => {
    if (selectedInstance) {
      loadInstanceMetrics(selectedInstance.instance_id)
    }
  }, [selectedInstance, timeRange])

  const loadInstances = async () => {
    try {
      setLoading(true)
      const data = await ApiService.getEC2Instances()
      setInstances(data)
      if (data.length > 0) {
        setSelectedInstance(data[0])
      }
    } catch (error) {
      console.error('Failed to load instances:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadInstanceMetrics = async (instanceId) => {
    try {
      setLoading(true)
      const data = await ApiService.getDetailedInstanceMetrics(instanceId, timeRange)
      setMetrics(data)
    } catch (error) {
      console.error('Failed to load metrics:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (state) => {
    switch (state) {
      case 'running': return 'text-green-600 bg-green-100'
      case 'stopped': return 'text-red-600 bg-red-100'
      case 'pending': return 'text-yellow-600 bg-yellow-100'
      default: return 'text-gray-600 bg-gray-100'
    }
  }

  const formatBytes = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex justify-between items-center">
          <h2 className="text-2xl font-bold text-gray-900">Detailed Monitoring</h2>
          <div className="flex space-x-4">
            <select
              value={timeRange}
              onChange={(e) => setTimeRange(Number(e.target.value))}
              className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value={1}>Last 1 Hour</option>
              <option value={6}>Last 6 Hours</option>
              <option value={24}>Last 24 Hours</option>
              <option value={168}>Last 7 Days</option>
            </select>
            <button
              onClick={() => loadInstances()}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              Refresh
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Instance List */}
        <div className="bg-white rounded-lg shadow">
          <div className="p-6 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">Instances</h3>
          </div>
          <div className="divide-y divide-gray-200">
            {instances.map((instance) => (
              <div
                key={instance.instance_id}
                onClick={() => setSelectedInstance(instance)}
                className={`p-4 cursor-pointer hover:bg-gray-50 ${
                  selectedInstance?.instance_id === instance.instance_id ? 'bg-blue-50' : ''
                }`}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-gray-900">
                      {instance.tags?.Name || instance.instance_id}
                    </p>
                    <p className="text-sm text-gray-500">{instance.instance_type}</p>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(instance.state)}`}>
                    {instance.state}
                  </span>
                </div>
                <div className="mt-2 text-sm text-gray-600">
                  <p>AZ: {instance.availability_zone}</p>
                  <p>IP: {instance.public_ip || instance.private_ip}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Detailed Metrics */}
        <div className="lg:col-span-2 bg-white rounded-lg shadow">
          {selectedInstance && (
            <div className="p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-gray-900">
                  {selectedInstance.tags?.Name || selectedInstance.instance_id}
                </h3>
                <div className="text-sm text-gray-500">
                  Last updated: {new Date().toLocaleTimeString()}
                </div>
              </div>

              {loading ? (
                <div className="flex justify-center items-center h-64">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                </div>
              ) : metrics ? (
                <div className="space-y-6">
                  {/* CPU Metrics */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <h4 className="text-sm font-medium text-gray-600">CPU Utilization</h4>
                      <p className="text-2xl font-bold text-gray-900">
                        {metrics.cpu_utilization?.toFixed(2) || 'N/A'}%
                      </p>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <h4 className="text-sm font-medium text-gray-600">Memory Usage</h4>
                      <p className="text-2xl font-bold text-gray-900">
                        {metrics.memory_utilization?.toFixed(2) || 'N/A'}%
                      </p>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <h4 className="text-sm font-medium text-gray-600">Disk Usage</h4>
                      <p className="text-2xl font-bold text-gray-900">
                        {metrics.disk_utilization?.toFixed(2) || 'N/A'}%
                      </p>
                    </div>
                  </div>

                  {/* Network Metrics */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <h4 className="text-sm font-medium text-gray-600">Network In</h4>
                      <p className="text-lg font-semibold text-gray-900">
                        {formatBytes(metrics.network_in || 0)}
                      </p>
                    </div>
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <h4 className="text-sm font-medium text-gray-600">Network Out</h4>
                      <p className="text-lg font-semibold text-gray-900">
                        {formatBytes(metrics.network_out || 0)}
                      </p>
                    </div>
                  </div>

                  {/* Instance Details */}
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="text-sm font-medium text-gray-600 mb-3">Instance Details</h4>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="text-gray-500">Instance ID:</span>
                        <p className="font-medium">{selectedInstance.instance_id}</p>
                      </div>
                      <div>
                        <span className="text-gray-500">Instance Type:</span>
                        <p className="font-medium">{selectedInstance.instance_type}</p>
                      </div>
                      <div>
                        <span className="text-gray-500">Launch Time:</span>
                        <p className="font-medium">
                          {new Date(selectedInstance.launch_time).toLocaleString()}
                        </p>
                      </div>
                      <div>
                        <span className="text-gray-500">Architecture:</span>
                        <p className="font-medium">{selectedInstance.architecture}</p>
                      </div>
                      <div>
                        <span className="text-gray-500">VPC ID:</span>
                        <p className="font-medium">{selectedInstance.vpc_id}</p>
                      </div>
                      <div>
                        <span className="text-gray-500">Subnet ID:</span>
                        <p className="font-medium">{selectedInstance.subnet_id}</p>
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center text-gray-500 py-8">
                  No metrics available for this instance
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default DetailedMonitoring

