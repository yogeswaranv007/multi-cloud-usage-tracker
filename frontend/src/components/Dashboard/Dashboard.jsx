import React, { useEffect, useState } from 'react'
import { 
  Server, 
  Activity, 
  DollarSign, 
  TrendingUp, 
  TrendingDown, 
  Cpu, 
  HardDrive, 
  Network,
  Clock,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Zap,
  Globe,
  Database,
  BarChart3,
  PieChart,
  ArrowUpRight,
  ArrowDownRight,
  RefreshCw
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function Dashboard() {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [metrics, setMetrics] = useState(null)
  const [cost, setCost] = useState(null)
  const [instances, setInstances] = useState([])
  const [refreshing, setRefreshing] = useState(false)

  const loadDashboard = async () => {
    try {
      setRefreshing(true)
      setError(null) // Clear previous errors
      const [m, c, inst] = await Promise.all([
        ApiService.getDashboardMetrics(24),
        ApiService.getCostSummary(30),
        ApiService.getEC2Instances()
      ])
      setMetrics(m)
      setCost(c)
      setInstances(inst.instances || inst)
    } catch (error) {
      console.error('Failed to load dashboard:', error)
      setError(error.message || 'Failed to connect to backend server')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    loadDashboard()
    const interval = setInterval(loadDashboard, 30000) // Auto-refresh every 30 seconds
    return () => clearInterval(interval)
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <RefreshCw className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading Dashboard...</p>
        </div>
      </div>
    )
  }

  // Error state
  if (error) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center max-w-md">
          <div className="p-2 bg-red-50 rounded-lg mb-4">
            <AlertTriangle className="w-12 h-12 text-red-600 mx-auto" />
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Connection Error</h3>
          <p className="text-gray-600 mb-4">{error}</p>
          <div className="space-y-2 text-sm text-gray-500">
            <p>Make sure the backend server is running on http://localhost:8000</p>
            <p>Check the browser console for more details</p>
          </div>
          <button
            onClick={loadDashboard}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Retry Connection
          </button>
        </div>
      </div>
    )
  }

  const totalResources = metrics?.total_resources ?? 0
  const runningResources = metrics?.running_resources ?? 0
  const stoppedResources = metrics?.stopped_resources ?? 0
  const totalCost = cost?.total_cost ?? 0
  const avgCPU = metrics?.avg_cpu_utilization ?? 0

  return (
    <div className="space-y-8">
      {/* Header with Refresh */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">System Overview</h2>
          <p className="text-gray-600 mt-1">Real-time infrastructure monitoring and insights</p>
        </div>
        <button
          onClick={loadDashboard}
          disabled={refreshing}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard
          title="Total Resources"
          value={totalResources}
          icon={Server}
          color="blue"
          trend={runningResources > stoppedResources ? 'up' : 'down'}
          trendValue={`${runningResources} active`}
        />
        <MetricCard
          title="Running Instances"
          value={runningResources}
          icon={Activity}
          color="green"
          trend="up"
          trendValue={`${Math.round((runningResources / Math.max(totalResources, 1)) * 100)}% uptime`}
        />
        <MetricCard
          title="Average CPU"
          value={`${avgCPU.toFixed(1)}%`}
          icon={Cpu}
          color={avgCPU > 80 ? 'red' : avgCPU > 60 ? 'orange' : 'green'}
          trend={avgCPU > 70 ? 'up' : 'down'}
          trendValue={avgCPU > 80 ? 'High usage' : 'Normal'}
        />
        <MetricCard
          title="Monthly Cost"
          value={`$${totalCost.toFixed(2)}`}
          icon={DollarSign}
          color="purple"
          trend={cost?.cost_trend?.trend === 'increasing' ? 'up' : 'down'}
          trendValue={`${cost?.cost_trend?.change_percentage ?? 0}% vs last month`}
        />
      </div>

      {/* Charts and Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Resource Distribution */}
        <AnalyticsCard
          title="Resource Distribution"
          icon={PieChart}
          description="Instance types across your infrastructure"
        >
          <div className="space-y-3">
            {Object.entries(metrics?.resource_distribution ?? {}).length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <Database className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                <p>No resource data available</p>
              </div>
            ) : (
              Object.entries(metrics?.resource_distribution ?? {}).map(([type, count]) => (
                <div key={type} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center gap-3">
                    <div className="w-3 h-3 bg-blue-500 rounded-full"></div>
                    <span className="font-medium text-gray-900">{type}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm text-gray-600">{count} instances</span>
                    <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs font-medium">
                      {Math.round((count / Math.max(totalResources, 1)) * 100)}%
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </AnalyticsCard>

        {/* Cost Trend */}
        <AnalyticsCard
          title="Cost Trend"
          icon={BarChart3}
          description="Daily spending over the last 14 days"
        >
          <div className="space-y-4">
            <CostChart values={cost?.cost_trend?.daily?.slice(-14) || []} />
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4 pt-4 border-t border-gray-100">
              <div className="text-center">
                <div className="text-sm text-gray-600">Trend Direction</div>
                <div className="flex items-center justify-center gap-1 mt-1">
                  {cost?.cost_trend?.trend === 'increasing' ? (
                    <>
                      <TrendingUp className="w-4 h-4 text-red-500" />
                      <span className="text-red-600 font-medium">Increasing</span>
                    </>
                  ) : (
                    <>
                      <TrendingDown className="w-4 h-4 text-green-500" />
                      <span className="text-green-600 font-medium">Decreasing</span>
                    </>
                  )}
                </div>
              </div>
              <div className="text-center">
                <div className="text-sm text-gray-600">Change Rate</div>
                <div className="font-semibold text-lg mt-1">
                  {cost?.cost_trend?.change_percentage?.toFixed(1) || 0}%
                </div>
              </div>
              <div className="text-center">
                <div className="text-sm text-gray-600">Avg Daily</div>
                <div className="font-semibold text-lg mt-1">
                  ${cost?.cost_trend?.last_week_average?.toFixed(2) || '0.00'}
                </div>
              </div>
            </div>
          </div>
        </AnalyticsCard>
      </div>

      {/* Instance Status Table */}
      <AnalyticsCard
        title="Instance Overview"
        icon={Server}
        description="Current status of your EC2 instances"
      >
        <div className="overflow-x-auto">
          {instances.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <Server className="w-16 h-16 mx-auto mb-4 text-gray-300" />
              <h3 className="text-lg font-medium mb-2">No Instances Found</h3>
              <p>Start by launching your first EC2 instance</p>
            </div>
          ) : (
            <table className="min-w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 font-medium text-gray-900">Instance</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-900">Type</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-900">Status</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-900">Zone</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-900">Actions</th>
                </tr>
              </thead>
              <tbody>
                {instances.slice(0, 8).map(instance => {
                  const state = typeof instance.state === 'string' ? instance.state : instance.state?.value
                  return (
                    <tr key={instance.instance_id} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-3 px-4">
                        <div>
                          <div className="font-medium text-gray-900">{instance.instance_id}</div>
                          <div className="text-sm text-gray-500">{instance.tags?.Name || 'Unnamed'}</div>
                        </div>
                      </td>
                      <td className="py-3 px-4 text-sm text-gray-600">{instance.instance_type}</td>
                      <td className="py-3 px-4">
                        <StatusBadge status={state} />
                      </td>
                      <td className="py-3 px-4 text-sm text-gray-600">{instance.availability_zone}</td>
                      <td className="py-3 px-4">
                        <button className="text-blue-600 hover:text-blue-800 text-sm font-medium">
                          View Details
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          )}
        </div>
      </AnalyticsCard>
    </div>
  )
}

function MetricCard({ title, value, icon: Icon, color, trend, trendValue }) {
  const colorClasses = {
    blue: 'from-blue-500 to-blue-600',
    green: 'from-green-500 to-green-600',
    red: 'from-red-500 to-red-600',
    orange: 'from-orange-500 to-orange-600',
    purple: 'from-purple-500 to-purple-600'
  }

  const iconBgClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    red: 'bg-red-50 text-red-600',
    orange: 'bg-orange-50 text-orange-600',
    purple: 'bg-purple-50 text-purple-600'
  }

  return (
    <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-xl ${iconBgClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
        <div className="flex items-center gap-1 text-sm">
          {trend === 'up' ? (
            <ArrowUpRight className="w-4 h-4 text-green-500" />
          ) : (
            <ArrowDownRight className="w-4 h-4 text-red-500" />
          )}
        </div>
      </div>
      
      <div className="space-y-2">
        <h3 className="text-gray-600 text-sm font-medium">{title}</h3>
        <div className="text-3xl font-bold text-gray-900">{value}</div>
        <div className="text-xs text-gray-500">{trendValue}</div>
      </div>
    </div>
  )
}

function AnalyticsCard({ title, icon: Icon, description, children }) {
  return (
    <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 bg-gray-50 rounded-lg">
          <Icon className="w-5 h-5 text-gray-600" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
          <p className="text-sm text-gray-600">{description}</p>
        </div>
      </div>
      {children}
    </div>
  )
}

function StatusBadge({ status }) {
  const statusConfig = {
    running: { icon: CheckCircle, text: 'Running', classes: 'bg-green-100 text-green-700' },
    stopped: { icon: XCircle, text: 'Stopped', classes: 'bg-red-100 text-red-700' },
    pending: { icon: Clock, text: 'Pending', classes: 'bg-yellow-100 text-yellow-700' },
    terminating: { icon: AlertTriangle, text: 'Terminating', classes: 'bg-orange-100 text-orange-700' }
  }

  const config = statusConfig[status] || statusConfig.stopped
  const Icon = config.icon

  return (
    <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${config.classes}`}>
      <Icon className="w-3 h-3" />
      {config.text}
    </div>
  )
}

function CostChart({ values }) {
  if (!values || values.length === 0) {
    return (
      <div className="flex items-center justify-center h-32 text-gray-500">
        <div className="text-center">
          <BarChart3 className="w-8 h-8 mx-auto mb-2 text-gray-300" />
          <p className="text-sm">No cost data available</p>
        </div>
      </div>
    )
  }

  const max = Math.max(...values)
  const min = Math.min(...values)
  const range = max - min

  // Create Y-axis labels for cost
  const yAxisLabels = []
  const stepCount = 4
  for (let i = 0; i <= stepCount; i++) {
    const value = min + (range * i / stepCount)
    yAxisLabels.push(`$${value.toFixed(2)}`)
  }

  return (
    <div className="relative h-40 w-full">
      {/* Y-Axis Labels */}
      <div className="absolute left-0 top-0 h-32 w-12 flex flex-col justify-between text-xs text-gray-500 pr-2">
        {yAxisLabels.reverse().map((label, index) => (
          <div key={index} className="flex items-center justify-end h-4">
            <span>{label}</span>
          </div>
        ))}
      </div>

      {/* Chart Area with Grid */}
      <div className="ml-12 mr-4 h-32 relative">
        {/* Horizontal Grid Lines */}
        <div className="absolute inset-0">
          {[0, 25, 50, 75, 100].map((percent) => (
            <div
              key={percent}
              className="absolute w-full border-t border-gray-200 border-dashed"
              style={{ top: `${percent}%` }}
            />
          ))}
        </div>

        {/* Chart Bars */}
        <div className="flex items-end justify-between gap-1 h-full px-2 relative z-10">
          {values.map((value, index) => {
            const height = max > 0 ? Math.max(8, ((value - min) / range) * 100) : 8
            const isHighest = value === max
            const isLowest = value === min
            
            return (
              <div key={index} className="flex flex-col items-center gap-1 group">
                <div 
                  className={`w-6 rounded-t transition-all hover:opacity-80 hover:scale-105 cursor-pointer ${
                    isHighest ? 'bg-red-400' : isLowest ? 'bg-green-400' : 'bg-blue-400'
                  }`}
                  style={{ height: `${height}%`, minHeight: '4px' }}
                  title={`Day ${index + 1}: $${value.toFixed(2)}`}
                />
                {/* Value label on hover */}
                <div className="invisible group-hover:visible absolute -top-8 bg-gray-800 text-white text-xs px-2 py-1 rounded whitespace-nowrap z-20">
                  ${value.toFixed(2)}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* X-Axis Labels */}
      <div className="absolute bottom-0 left-12 right-4 h-8 flex justify-between items-center text-xs text-gray-500">
        <span>-{values.length}d</span>
        <span className="text-center">Daily Cost Trend</span>
        <span>Today</span>
      </div>

      {/* Summary Stats */}
      <div className="absolute top-1 right-1 bg-white shadow-sm rounded px-2 py-1 text-xs border">
        <div className="text-green-600">Min: ${min.toFixed(2)}</div>
        <div className="text-red-600">Max: ${max.toFixed(2)}</div>
      </div>
    </div>
  )
}