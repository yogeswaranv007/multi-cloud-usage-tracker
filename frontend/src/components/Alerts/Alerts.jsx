import React, { useEffect, useState } from 'react'
import { 
  Bell, 
  AlertTriangle, 
  AlertCircle, 
  Info, 
  CheckCircle, 
  XCircle,
  Clock,
  Filter,
  Search,
  RefreshCw,
  Eye,
  EyeOff,
  Trash2,
  Calendar,
  TrendingUp,
  Activity,
  Shield,
  Zap
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function Alerts() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [refreshing, setRefreshing] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [severityFilter, setSeverityFilter] = useState('all')
  const [statusFilter, setStatusFilter] = useState('all')
  const [typeFilter, setTypeFilter] = useState('all')

  const load = async () => {
    try {
      setRefreshing(true)
      setError(null) // Clear previous errors
      const data = await ApiService.getAlerts()
      setAlerts(data || [])
    } catch (error) {
      console.error('Failed to load alerts:', error)
      setError(error.message || 'Failed to connect to backend')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => { 
    load()
    const interval = setInterval(load, 10000) // Auto-refresh every 10 seconds
    return () => clearInterval(interval)
  }, [])

  const acknowledge = async (id) => {
    try {
      await ApiService.acknowledgeAlert(id)
      await load()
    } catch (error) {
      console.error('Failed to acknowledge alert:', error)
    }
  }

  const dismissAlert = async (id) => {
    try {
      await ApiService.dismissAlert(id)
      await load()
    } catch (error) {
      console.error('Failed to dismiss alert:', error)
    }
  }

  const filteredAlerts = alerts.filter(alert => {
    const matchesSearch = alert.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         alert.alert_type.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         alert.alert_id.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesSeverity = severityFilter === 'all' || alert.severity === severityFilter
    const matchesStatus = statusFilter === 'all' || alert.status === statusFilter
    const matchesType = typeFilter === 'all' || alert.alert_type === typeFilter
    
    return matchesSearch && matchesSeverity && matchesStatus && matchesType
  })

  const getAlertStats = () => {
    const total = alerts.length
    const active = alerts.filter(a => a.status === 'active').length
    const critical = alerts.filter(a => a.severity === 'critical').length
    const acknowledged = alerts.filter(a => a.status === 'acknowledged').length
    
    return { total, active, critical, acknowledged }
  }

  const stats = getAlertStats()

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <RefreshCw className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading Alerts...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header with Stats */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              <div className="p-2 bg-red-50 rounded-lg">
                <Bell className="w-6 h-6 text-red-600" />
              </div>
              Alert Management
            </h2>
            <p className="text-gray-600 mt-1">Monitor and manage system alerts and notifications</p>
          </div>
          
          <button
            onClick={load}
            disabled={refreshing}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
          >
            <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <StatCard
            title="Total Alerts"
            value={stats.total}
            icon={Bell}
            color="blue"
          />
          <StatCard
            title="Active"
            value={stats.active}
            icon={Activity}
            color="orange"
          />
          <StatCard
            title="Critical"
            value={stats.critical}
            icon={AlertTriangle}
            color="red"
          />
          <StatCard
            title="Acknowledged"
            value={stats.acknowledged}
            icon={CheckCircle}
            color="green"
          />
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {/* Search */}
          <div className="lg:col-span-2 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
            <input
              type="text"
              placeholder="Search alerts..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
            />
          </div>
          
          {/* Severity Filter */}
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-3 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 bg-blue-50 text-gray-900"
          >
            <option value="all">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          
          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 bg-blue-50 text-gray-900"
          >
            <option value="all">All Statuses</option>
            <option value="active">Active</option>
            <option value="acknowledged">Acknowledged</option>
            <option value="resolved">Resolved</option>
          </select>
          
          {/* Type Filter */}
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="px-3 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 bg-blue-50 text-gray-900"
          >
            <option value="all">All Types</option>
            <option value="cpu">CPU</option>
            <option value="memory">Memory</option>
            <option value="disk">Disk</option>
            <option value="network">Network</option>
            <option value="security">Security</option>
            <option value="billing">Billing</option>
          </select>
        </div>
      </div>

      {/* Alerts List */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">
            Alerts ({filteredAlerts.length})
          </h3>
        </div>
        
        <div className="divide-y divide-gray-200">
          {filteredAlerts.length === 0 ? (
            <div className="text-center py-12">
              <Shield className="w-16 h-16 mx-auto mb-4 text-gray-300" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No Alerts Found</h3>
              <p className="text-gray-600">
                {alerts.length === 0 ? 'Your system is running smoothly!' : 'No alerts match your current filters.'}
              </p>
            </div>
          ) : (
            filteredAlerts.map(alert => (
              <AlertCard 
                key={alert.alert_id} 
                alert={alert} 
                onAcknowledge={acknowledge}
                onDismiss={dismissAlert}
              />
            ))
          )}
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value, icon: Icon, color }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    red: 'bg-red-50 text-red-600',
    orange: 'bg-orange-50 text-orange-600'
  }

  return (
    <div className="bg-gray-50 rounded-xl p-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-gray-600 text-sm">{title}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
        <div className={`p-2 rounded-lg ${colorClasses[color]}`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
    </div>
  )
}

function AlertCard({ alert, onAcknowledge, onDismiss }) {
  const getSeverityConfig = (severity) => {
    const configs = {
      critical: { 
        icon: AlertTriangle, 
        bgColor: 'bg-red-50', 
        borderColor: 'border-red-200', 
        textColor: 'text-red-700',
        iconColor: 'text-red-600'
      },
      high: { 
        icon: AlertCircle, 
        bgColor: 'bg-orange-50', 
        borderColor: 'border-orange-200', 
        textColor: 'text-orange-700',
        iconColor: 'text-orange-600'
      },
      medium: { 
        icon: Info, 
        bgColor: 'bg-yellow-50', 
        borderColor: 'border-yellow-200', 
        textColor: 'text-yellow-700',
        iconColor: 'text-yellow-600'
      },
      low: { 
        icon: Info, 
        bgColor: 'bg-blue-50', 
        borderColor: 'border-blue-200', 
        textColor: 'text-blue-700',
        iconColor: 'text-blue-600'
      }
    }
    return configs[severity] || configs.medium
  }

  const getStatusConfig = (status) => {
    const configs = {
      active: { 
        icon: Activity, 
        text: 'Active', 
        classes: 'bg-red-100 text-red-700 border-red-200' 
      },
      acknowledged: { 
        icon: Eye, 
        text: 'Acknowledged', 
        classes: 'bg-yellow-100 text-yellow-700 border-yellow-200' 
      },
      resolved: { 
        icon: CheckCircle, 
        text: 'Resolved', 
        classes: 'bg-green-100 text-green-700 border-green-200' 
      }
    }
    return configs[status] || configs.active
  }

  const getTypeIcon = (type) => {
    const icons = {
      cpu: Activity,
      memory: Activity,
      disk: Activity,
      network: Activity,
      security: Shield,
      billing: Activity,
      default: Bell
    }
    return icons[type] || icons.default
  }

  const severityConfig = getSeverityConfig(alert.severity)
  const statusConfig = getStatusConfig(alert.status)
  const TypeIcon = getTypeIcon(alert.alert_type)
  const SeverityIcon = severityConfig.icon
  const StatusIcon = statusConfig.icon

  return (
    <div className={`p-6 border-l-4 ${severityConfig.borderColor}`}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-3">
            <div className={`p-2 rounded-lg ${severityConfig.bgColor}`}>
              <SeverityIcon className={`w-4 h-4 ${severityConfig.iconColor}`} />
            </div>
            <div className={`p-2 rounded-lg bg-gray-100`}>
              <TypeIcon className="w-4 h-4 text-gray-600" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-medium text-gray-900">{alert.alert_id}</span>
                <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium border ${statusConfig.classes}`}>
                  <StatusIcon className="w-3 h-3" />
                  {statusConfig.text}
                </div>
                <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium border ${severityConfig.borderColor} ${severityConfig.bgColor} ${severityConfig.textColor}`}>
                  {alert.severity.charAt(0).toUpperCase() + alert.severity.slice(1)}
                </div>
              </div>
              <div className="text-sm text-gray-600 mt-1">
                {alert.alert_type} • {new Date(alert.timestamp).toLocaleString()}
              </div>
            </div>
          </div>
          
          <p className="text-gray-900 mb-3">{alert.message}</p>
          
          {alert.resource_id && (
            <div className="text-sm text-gray-600 mb-3">
              <span className="font-medium">Resource:</span> {alert.resource_id}
            </div>
          )}
        </div>
        
        <div className="flex items-center gap-2 ml-4">
          {alert.status === 'active' && (
            <button
              onClick={() => onAcknowledge(alert.alert_id)}
              className="flex items-center gap-1 px-3 py-1.5 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Eye className="w-3 h-3" />
              Acknowledge
            </button>
          )}
          <button
            onClick={() => onDismiss(alert.alert_id)}
            className="flex items-center gap-1 px-3 py-1.5 bg-gray-600 text-white text-sm rounded-lg hover:bg-gray-700 transition-colors"
          >
            <Trash2 className="w-3 h-3" />
            Dismiss
          </button>
        </div>
      </div>
    </div>
  )
}