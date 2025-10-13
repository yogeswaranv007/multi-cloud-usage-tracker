import React, { useEffect, useState } from 'react'
import { 
  Server, 
  Database, 
  Cloud, 
  Monitor, 
  RefreshCw, 
  CheckCircle, 
  AlertTriangle, 
  XCircle, 
  Activity,
  Cpu,
  MemoryStick,
  HardDrive,
  Network,
  MapPin,
  Clock,
  Zap,
  Eye,
  Settings,
  BarChart3
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function Monitoring() {
  const [status, setStatus] = useState([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [autoRefresh, setAutoRefresh] = useState(false)
  const [lastUpdated, setLastUpdated] = useState(null)

  const loadStatus = async () => {
    try {
      setRefreshing(true)
      const s = await ApiService.getResourcesStatus()
      setStatus(s || [])
      setLastUpdated(new Date())
    } catch (error) {
      console.error('Failed to load resource status:', error)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    loadStatus()
  }, [])

  useEffect(() => {
    let interval
    if (autoRefresh) {
      interval = setInterval(loadStatus, 30000) // 30 seconds
    }
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [autoRefresh])

  const getStatusStats = () => {
    const stats = {
      total: status.length,
      healthy: status.filter(r => r.status === 'healthy').length,
      warning: status.filter(r => r.status === 'warning').length,
      critical: status.filter(r => r.status === 'critical').length
    }
    return stats
  }

  const getResourceIcon = (type) => {
    const iconMap = {
      'ec2': Server,
      'rds': Database,
      's3': Cloud,
      'cloudwatch': Monitor,
      'lambda': Zap,
      'default': Activity
    }
    return iconMap[type.toLowerCase()] || iconMap.default
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <Activity className="w-12 h-12 text-blue-600 animate-pulse mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading resource status...</p>
        </div>
      </div>
    )
  }

  const stats = getStatusStats()

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              <div className="p-2 bg-gradient-to-r from-blue-100 to-green-100 rounded-lg">
                <Activity className="w-6 h-6 text-blue-600" />
              </div>
              Resource Monitoring
            </h2>
            <p className="text-gray-600 mt-1">Real-time status of your cloud resources</p>
            {lastUpdated && (
              <p className="text-sm text-gray-500 mt-1 flex items-center gap-1">
                <Clock className="w-4 h-4" />
                Last updated: {lastUpdated.toLocaleTimeString()}
              </p>
            )}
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
              <BarChart3 className="w-4 h-4" />
              Auto Refresh {autoRefresh ? 'ON' : 'OFF'}
            </button>
            
            <button
              onClick={loadStatus}
              disabled={refreshing}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
              Refresh
            </button>
          </div>
        </div>
        
        {/* Status Summary */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <StatusCard title="Total Resources" value={stats.total} icon={Server} color="blue" />
          <StatusCard title="Healthy" value={stats.healthy} icon={CheckCircle} color="green" />
          <StatusCard title="Warnings" value={stats.warning} icon={AlertTriangle} color="yellow" />
          <StatusCard title="Critical" value={stats.critical} icon={XCircle} color="red" />
        </div>
      </div>

      {/* Resource Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {status.length === 0 ? (
          <div className="col-span-full bg-white rounded-2xl shadow-lg border border-gray-100 p-12 text-center">
            <Server className="w-16 h-16 mx-auto mb-4 text-gray-300" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No Resources Found</h3>
            <p className="text-gray-600">No cloud resources are currently being monitored</p>
            <button
              onClick={loadStatus}
              className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Refresh Status
            </button>
          </div>
        ) : (
          status.map(resource => (
            <ResourceCard key={resource.resource_id} resource={resource} />
          ))
        )}
      </div>
    </div>
  )
}

function StatusCard({ title, value, icon: Icon, color }) {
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

function ResourceCard({ resource }) {
  const getStatusConfig = (status) => {
    const configs = {
      healthy: {
        bg: 'bg-green-50',
        border: 'border-green-200',
        text: 'text-green-700',
        icon: CheckCircle,
        badgeClasses: 'bg-green-100 text-green-800'
      },
      warning: {
        bg: 'bg-yellow-50',
        border: 'border-yellow-200',
        text: 'text-yellow-700',
        icon: AlertTriangle,
        badgeClasses: 'bg-yellow-100 text-yellow-800'
      },
      critical: {
        bg: 'bg-red-50',
        border: 'border-red-200',
        text: 'text-red-700',
        icon: XCircle,
        badgeClasses: 'bg-red-100 text-red-800'
      },
      unknown: {
        bg: 'bg-gray-50',
        border: 'border-gray-200',
        text: 'text-gray-700',
        icon: Activity,
        badgeClasses: 'bg-gray-100 text-gray-800'
      }
    }
    return configs[status] || configs.unknown
  }

  const getResourceIcon = (type) => {
    const iconMap = {
      'ec2': Server,
      'rds': Database,
      's3': Cloud,
      'cloudwatch': Monitor,
      'lambda': Zap,
      'default': Activity
    }
    return iconMap[type.toLowerCase()] || iconMap.default
  }

  const statusConfig = getStatusConfig(resource.status)
  const ResourceIcon = getResourceIcon(resource.resource_type)
  const StatusIcon = statusConfig.icon

  return (
    <div className={`bg-white rounded-2xl shadow-lg border-2 ${statusConfig.border} p-6 hover:shadow-xl transition-all duration-200`}>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className={`p-3 ${statusConfig.bg} rounded-lg`}>
            <ResourceIcon className="w-6 h-6 text-gray-700" />
          </div>
          <div>
            <h3 className="font-semibold text-gray-900 text-lg">{resource.resource_id}</h3>
            <p className="text-sm text-gray-600 capitalize">{resource.resource_type}</p>
          </div>
        </div>
        
        <div className={`flex items-center gap-2 px-3 py-1 rounded-full text-sm font-medium ${statusConfig.badgeClasses}`}>
          <StatusIcon className="w-4 h-4" />
          {resource.status}
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-600 flex items-center gap-1">
            <MapPin className="w-4 h-4" />
            Region:
          </span>
          <span className="font-medium text-gray-900">{resource.region}</span>
        </div>

        {resource.metrics && (
          <div className="pt-3 border-t border-gray-200">
            <h4 className="text-sm font-medium text-gray-900 mb-2">Current Metrics</h4>
            <div className="grid grid-cols-2 gap-2">
              {resource.cpu_utilization && (
                <MetricItem
                  icon={Cpu}
                  label="CPU"
                  value={`${resource.cpu_utilization.toFixed(1)}%`}
                  color={resource.cpu_utilization > 80 ? 'text-red-600' : resource.cpu_utilization > 60 ? 'text-yellow-600' : 'text-green-600'}
                />
              )}
              {resource.memory_utilization && (
                <MetricItem
                  icon={MemoryStick}
                  label="Memory"
                  value={`${resource.memory_utilization.toFixed(1)}%`}
                  color={resource.memory_utilization > 80 ? 'text-red-600' : resource.memory_utilization > 60 ? 'text-yellow-600' : 'text-green-600'}
                />
              )}
              {resource.disk_utilization && (
                <MetricItem
                  icon={HardDrive}
                  label="Disk"
                  value={`${resource.disk_utilization.toFixed(1)}%`}
                  color={resource.disk_utilization > 80 ? 'text-red-600' : resource.disk_utilization > 60 ? 'text-yellow-600' : 'text-green-600'}
                />
              )}
              {resource.network_in && (
                <MetricItem
                  icon={Network}
                  label="Network"
                  value={formatBytes(resource.network_in)}
                  color="text-blue-600"
                />
              )}
            </div>
          </div>
        )}

        <div className="pt-3 border-t border-gray-200">
          <div className="flex gap-2">
            <button className="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm">
              <Eye className="w-4 h-4" />
              Details
            </button>
            <button className="flex items-center justify-center gap-2 px-3 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm">
              <Settings className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

function MetricItem({ icon: Icon, label, value, color }) {
  return (
    <div className="flex items-center gap-2 text-xs">
      <Icon className={`w-3 h-3 ${color}`} />
      <span className="text-gray-600">{label}:</span>
      <span className={`font-medium ${color}`}>{value}</span>
    </div>
  )
}

function formatBytes(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}