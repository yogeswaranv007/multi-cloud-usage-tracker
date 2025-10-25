import React, { useState, useEffect } from 'react'
import { 
  Activity, 
  Cpu, 
  HardDrive, 
  Network, 
  MemoryStick,
  Server,
  Clock,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle,
  XCircle,
  RefreshCw,
  Filter,
  Search,
  Calendar,
  BarChart3,
  LineChart,
  Monitor,
  Zap
} from 'lucide-react'
import ApiService from '../../services/ApiService'

const DetailedMonitoring = () => {
  const [instances, setInstances] = useState([])
  const [selectedInstance, setSelectedInstance] = useState(null)
  const [metrics, setMetrics] = useState(null)
  const [loading, setLoading] = useState(false)
  const [timeRange, setTimeRange] = useState(24)
  const [refreshing, setRefreshing] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [filterState, setFilterState] = useState('all')
  const [cloudProvider, setCloudProvider] = useState('aws') // 'aws' or 'azure'

  useEffect(() => {
    loadInstances()
  }, [cloudProvider]) // Reload when provider changes

  useEffect(() => {
    if (selectedInstance) {
      loadInstanceMetrics(selectedInstance.instance_id)
    }
  }, [selectedInstance, timeRange])

  const loadInstances = async () => {
    try {
      setLoading(true)
      let instanceList = []
      
      if (cloudProvider === 'aws') {
        const data = await ApiService.getEC2Instances()
        instanceList = data.instances || data
      } else if (cloudProvider === 'azure') {
        const data = await ApiService.getAzureVMs().catch(() => ({ vms: [] }))
        instanceList = data.vms || []
      }
      
      setInstances(instanceList)
      if (instanceList.length > 0) {
        setSelectedInstance(instanceList[0])
      } else {
        setSelectedInstance(null)
      }
    } catch (error) {
      console.error('Failed to load instances:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadInstanceMetrics = async (instanceId) => {
    try {
      setRefreshing(true)
      console.log('🔍 Loading metrics for instance:', instanceId)
      const data = await ApiService.getDetailedInstanceMetrics(instanceId, timeRange)
      console.log('📊 Received metrics data:', data)
      console.log('📈 Chart data available:', data?.chart_data)
      setMetrics(data)
    } catch (error) {
      console.error('❌ Failed to load metrics:', error)
    } finally {
      setRefreshing(false)
    }
  }

  const filteredInstances = instances.filter(instance => {
    // Handle both AWS and Azure formats
    const id = cloudProvider === 'aws' ? instance.instance_id : (instance.name || instance.id)
    const name = cloudProvider === 'aws' ? instance.tags?.Name : instance.name
    
    const matchesSearch = id?.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (name && name.toLowerCase().includes(searchTerm.toLowerCase()))
                         
    const state = cloudProvider === 'aws' ? 
      (typeof instance.state === 'string' ? instance.state : instance.state?.value) :
      (instance.status?.replace('PowerState/', '') || instance.status)
      
    const matchesFilter = filterState === 'all' || state === filterState
    return matchesSearch && matchesFilter
  })

  if (loading && !selectedInstance) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <RefreshCw className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading Monitoring Data...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header with Controls */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              <div className="p-2 bg-blue-50 rounded-lg">
                <Monitor className="w-6 h-6 text-blue-600" />
              </div>
              {cloudProvider === 'aws' ? 'AWS EC2 Monitoring' : 'Azure VM Monitoring'}
            </h2>
            <p className="text-gray-600 mt-1">Real-time performance metrics and system health</p>
          </div>
          
          <div className="flex flex-col sm:flex-row gap-3">
            {/* Cloud Provider Toggle Switch */}
            <div className="flex items-center space-x-3 bg-gray-50 px-4 py-2 rounded-lg">
              <span className={`text-sm font-medium ${cloudProvider === 'aws' ? 'text-orange-600' : 'text-gray-400'}`}>
                AWS
              </span>
              
              <button
                onClick={() => setCloudProvider(cloudProvider === 'aws' ? 'azure' : 'aws')}
                className={`relative inline-flex h-6 w-12 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 ${
                  cloudProvider === 'azure' 
                    ? 'bg-blue-600' 
                    : 'bg-orange-500'
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                    cloudProvider === 'azure' ? 'translate-x-7' : 'translate-x-1'
                  }`}
                />
              </button>
              
              <span className={`text-sm font-medium ${cloudProvider === 'azure' ? 'text-blue-600' : 'text-gray-400'}`}>
                Azure
              </span>
            </div>
            {/* Time Range Selector */}
            <select
              value={timeRange}
              onChange={(e) => setTimeRange(Number(e.target.value))}
              className="px-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900"
            >
              <option value={1}>Last Hour</option>
              <option value={6}>Last 6 Hours</option>
              <option value={24}>Last 24 Hours</option>
              <option value={168}>Last Week</option>
            </select>
            
            {/* Refresh Button */}
            <button
              onClick={() => {
                loadInstances()
                if (selectedInstance) loadInstanceMetrics(selectedInstance.instance_id)
              }}
              disabled={refreshing}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
              Refresh
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Instance Selector */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Server className="w-5 h-5" />
              Instances ({instances.length})
            </h3>
            
            {/* Search and Filter */}
            <div className="space-y-3 mb-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <input
                  type="text"
                  placeholder="Search instances..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full pl-10 pr-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
                />
              </div>
              
              <select
                value={filterState}
                onChange={(e) => setFilterState(e.target.value)}
                className="w-full px-3 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 bg-blue-50 text-gray-900"
              >
                <option value="all">All States</option>
                <option value="running">Running</option>
                <option value="stopped">Stopped</option>
                <option value="pending">Pending</option>
              </select>
            </div>

            {/* Instance List */}
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {filteredInstances.map((instance) => {
                const state = typeof instance.state === 'string' ? instance.state : instance.state?.value
                const isSelected = selectedInstance?.instance_id === instance.instance_id
                
                return (
                  <button
                    key={instance.instance_id}
                    onClick={() => setSelectedInstance(instance)}
                    className={`w-full text-left p-3 rounded-lg border-2 transition-all ${
                      isSelected 
                        ? 'border-blue-500 bg-blue-50' 
                        : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-gray-900 text-sm truncate">
                        {instance.instance_id}
                      </span>
                      <InstanceStatusBadge status={state} />
                    </div>
                    <div className="text-xs text-gray-600">
                      <div>{instance.tags?.Name || 'Unnamed'}</div>
                      <div className="mt-1">{instance.instance_type}</div>
                    </div>
                  </button>
                )
              })}
              
              {filteredInstances.length === 0 && (
                <div className="text-center py-8 text-gray-500">
                  <Server className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                  <p className="text-sm">No instances found</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Metrics Display */}
        <div className="lg:col-span-3">
          {selectedInstance ? (
            <div className="space-y-6">
              {/* Instance Info Header */}
              <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900">{selectedInstance.instance_id}</h3>
                    <p className="text-gray-600">{selectedInstance.tags?.Name || 'Unnamed Instance'}</p>
                  </div>
                  <div className="text-right">
                    <InstanceStatusBadge status={typeof selectedInstance.state === 'string' ? selectedInstance.state : selectedInstance.state?.value} />
                    <p className="text-sm text-gray-600 mt-1">{selectedInstance.instance_type}</p>
                  </div>
                </div>
              </div>

              {/* Metrics Grid */}
              {metrics ? (
                <>
                  {/* Quick Stats */}
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                    <MetricCard
                      title="CPU Utilization"
                      value={`${(metrics.cpu_utilization || 0).toFixed(1)}%`}
                      icon={Cpu}
                      color={metrics.cpu_utilization > 80 ? 'red' : metrics.cpu_utilization > 60 ? 'orange' : 'green'}
                      trend={metrics.cpu_utilization > 50 ? 'up' : 'down'}
                    />
                    <MetricCard
                      title="Memory Usage"
                      value={`${(metrics.memory_utilization || 0).toFixed(1)}%`}
                      icon={MemoryStick}
                      color={metrics.memory_utilization > 80 ? 'red' : metrics.memory_utilization > 60 ? 'orange' : 'green'}
                      trend={metrics.memory_utilization > 50 ? 'up' : 'down'}
                    />
                    <MetricCard
                      title="Network In"
                      value={formatBytes(metrics.network_in || 0)}
                      icon={Network}
                      color="blue"
                      trend="stable"
                    />
                    <MetricCard
                      title="Disk Usage"
                      value={`${(metrics.disk_utilization || 0).toFixed(1)}%`}
                      icon={HardDrive}
                      color={metrics.disk_utilization > 80 ? 'red' : 'green'}
                      trend={metrics.disk_utilization > 50 ? 'up' : 'down'}
                    />
                  </div>

                  {/* Current Metrics Summary */}
                  <div className="bg-white rounded-xl shadow-md border border-gray-100 p-6">
                    <h4 className="text-lg font-semibold text-gray-900 mb-4">Current Performance Summary</h4>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="text-center">
                        <div className="text-2xl font-bold text-blue-600">{(metrics.cpu_utilization || 0).toFixed(1)}%</div>
                        <div className="text-sm text-gray-600">CPU Usage</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-green-600">{(metrics.memory_utilization || 0).toFixed(1)}%</div>
                        <div className="text-sm text-gray-600">Memory Usage</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-purple-600">{formatBytes(metrics.network_in || 0)}</div>
                        <div className="text-sm text-gray-600">Network In</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-orange-600">{(metrics.disk_utilization || 0).toFixed(1)}%</div>
                        <div className="text-sm text-gray-600">Disk Usage</div>
                      </div>
                    </div>
                  </div>

                  {/* Performance Charts */}
                  <div className="space-y-6">
                    <h4 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                      <BarChart3 className="w-5 h-5" />
                      Performance Charts
                    </h4>
                    {metrics.chart_data ? (
                      <div className="space-y-6">
                        {metrics.chart_data.cpu && (
                          <LargeChartCard
                            title="CPU Utilization Over Time"
                            icon={Cpu}
                            data={metrics.chart_data.cpu}
                            unit="%"
                            color="blue"
                          />
                        )}
                        {metrics.chart_data.memory && (
                          <LargeChartCard
                            title="Memory Usage Over Time"
                            icon={MemoryStick}
                            data={metrics.chart_data.memory}
                            unit="%"
                            color="green"
                          />
                        )}
                        {metrics.chart_data.disk && (
                          <LargeChartCard
                            title="Disk Usage Over Time"
                            icon={HardDrive}
                            data={metrics.chart_data.disk}
                            unit="%"
                            color="orange"
                          />
                        )}
                      </div>
                    ) : (
                      <div className="bg-white rounded-xl shadow-md border border-gray-100 p-8 text-center">
                        <BarChart3 className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                        <h4 className="text-lg font-medium text-gray-900 mb-2">Charts Loading...</h4>
                        <p className="text-gray-600">Performance charts will appear here once data is loaded</p>
                      </div>
                    )}
                  </div>
                </>
              ) : refreshing ? (
                <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-12 text-center">
                  <RefreshCw className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-600" />
                  <p className="text-gray-600">Loading metrics...</p>
                </div>
              ) : (
                <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-12 text-center">
                  <BarChart3 className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No Metrics Available</h3>
                  <p className="text-gray-600">Metrics data is not available for this instance</p>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-12 text-center">
              <Monitor className="w-16 h-16 mx-auto mb-4 text-gray-300" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">Select an Instance</h3>
              <p className="text-gray-600">Choose an instance from the list to view its metrics</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function InstanceStatusBadge({ status }) {
  const statusConfig = {
    running: { icon: CheckCircle, text: 'Running', classes: 'bg-green-100 text-green-700 border-green-200' },
    stopped: { icon: XCircle, text: 'Stopped', classes: 'bg-red-100 text-red-700 border-red-200' },
    pending: { icon: Clock, text: 'Pending', classes: 'bg-yellow-100 text-yellow-700 border-yellow-200' },
    terminating: { icon: AlertTriangle, text: 'Terminating', classes: 'bg-orange-100 text-orange-700 border-orange-200' }
  }

  const config = statusConfig[status] || statusConfig.stopped
  const Icon = config.icon

  return (
    <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium border ${config.classes}`}>
      <Icon className="w-3 h-3" />
      {config.text}
    </div>
  )
}

function MetricCard({ title, value, icon: Icon, color, trend }) {
  const colorClasses = {
    blue: 'from-blue-500 to-blue-600 bg-blue-50 text-blue-600',
    green: 'from-green-500 to-green-600 bg-green-50 text-green-600',
    red: 'from-red-500 to-red-600 bg-red-50 text-red-600',
    orange: 'from-orange-500 to-orange-600 bg-orange-50 text-orange-600',
    purple: 'from-purple-500 to-purple-600 bg-purple-50 text-purple-600'
  }

  const [bgColor, iconColor] = colorClasses[color]?.split(' ') || ['bg-gray-50', 'text-gray-600']

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-100 p-4 hover:shadow-lg transition-shadow">
      <div className="flex items-center justify-between mb-3">
        <div className={`p-2 rounded-lg ${bgColor}`}>
          <Icon className={`w-5 h-5 ${iconColor}`} />
        </div>
        <div className="flex items-center gap-1">
          {trend === 'up' ? (
            <TrendingUp className="w-4 h-4 text-green-500" />
          ) : trend === 'down' ? (
            <TrendingDown className="w-4 h-4 text-red-500" />
          ) : null}
        </div>
      </div>
      <div>
        <div className="text-2xl font-bold text-gray-900 mb-1">{value}</div>
        <div className="text-sm text-gray-600">{title}</div>
      </div>
    </div>
  )
}

function LargeChartCard({ title, icon: Icon, data, unit, color }) {
  console.log(`📈 LargeChartCard "${title}":`, { dataLength: data?.length, color, unit })
  
  const colorClasses = {
    blue: { bg: 'bg-blue-50', border: 'border-blue-200', text: 'text-blue-600', accent: 'bg-blue-500' },
    green: { bg: 'bg-green-50', border: 'border-green-200', text: 'text-green-600', accent: 'bg-green-500' },
    orange: { bg: 'bg-orange-50', border: 'border-orange-200', text: 'text-orange-600', accent: 'bg-orange-500' },
    red: { bg: 'bg-red-50', border: 'border-red-200', text: 'text-red-600', accent: 'bg-red-500' },
    purple: { bg: 'bg-purple-50', border: 'border-purple-200', text: 'text-purple-600', accent: 'bg-purple-500' }
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden">
      {/* Clean header */}
      <div className={`${colorClasses[color]?.bg || 'bg-gray-50'} px-6 py-4 border-b border-gray-100`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className={`p-2 ${colorClasses[color]?.accent || 'bg-gray-500'} rounded-md`}>
              <Icon className="w-4 h-4 text-white" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
              <p className="text-sm text-gray-500">{data?.length || 0} data points</p>
            </div>
          </div>
          
          {data && data.length > 0 && (
            <div className="text-right">
              <div className="text-xs text-gray-500 uppercase tracking-wide">Current</div>
              <div className={`text-xl font-bold ${colorClasses[color]?.text || 'text-gray-600'}`}>
                {data[data.length - 1]?.value?.toFixed(1) || 0}{unit}
              </div>
            </div>
          )}
        </div>
      </div>
      
      {/* Optimized chart area - fits properly */}
      <div className="h-72 w-full p-3 overflow-hidden">{/* Reduced height and added overflow protection */}
        {data && data.length > 0 ? (
          <FullSizeChart 
            data={data} 
            color={colorClasses[color]?.bg || 'bg-gray-400'} 
            unit={unit}
            title={title}
          />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-500">
            <div className="text-center">
              <LineChart className="w-12 h-12 mx-auto mb-4 text-gray-300" />
              <p className="text-lg font-medium">No chart data available</p>
              <p className="text-sm text-gray-400">Waiting for metrics data...</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

function FullSizeChart({ data, color, unit, title }) {
  if (!data || data.length === 0) return null

  // Vibrant light RGB color system with energetic gradients
  const getBarColors = (colorName) => {
    const colorSchemes = {
      blue: {
        primary: '#00BFFF',
        gradient: 'linear-gradient(135deg, #87CEEB, #00BFFF, #1E90FF)',
        shadow: '#00BFFF40',
        border: '#4169E1'
      },
      green: {
        primary: '#00FF7F',
        gradient: 'linear-gradient(135deg, #98FB98, #00FF7F, #32CD32)',
        shadow: '#00FF7F40',
        border: '#228B22'
      },
      red: {
        primary: '#FF6B6B',
        gradient: 'linear-gradient(135deg, #FFB3BA, #FF6B6B, #FF4757)',
        shadow: '#FF6B6B40',
        border: '#E74C3C'
      },
      orange: {
        primary: '#FFA500',
        gradient: 'linear-gradient(135deg, #FFCC99, #FFA500, #FF8C00)',
        shadow: '#FFA50040',
        border: '#FF6347'
      },
      purple: {
        primary: '#DA70D6',
        gradient: 'linear-gradient(135deg, #E6E6FA, #DA70D6, #BA55D3)',
        shadow: '#DA70D640',
        border: '#9932CC'
      }
    }
    return colorSchemes[colorName] || {
      primary: '#87CEEB',
      gradient: 'linear-gradient(135deg, #F0F8FF, #87CEEB, #4682B4)',
      shadow: '#87CEEB40',
      border: '#4682B4'
    }
  }

  const colorScheme = getBarColors(color)

  // Extract values and ensure they're numbers
  const values = data.map(d => {
    const val = typeof d === 'object' ? (d.value || 0) : d
    return parseFloat(val) || 0
  })
  
  const max = Math.max(...values, 1)
  const min = Math.min(...values)
  const range = max - min || 1
  
  // Smart axis scaling for better visibility
  let displayMin, displayMax, displayRange
  
  if (range < 1) {
    // For very small ranges, create a tight range
    const padding = Math.max(range * 0.3, 0.1)
    displayMin = Math.max(0, min - padding)
    displayMax = max + padding
  } else if (range < 10) {
    // For small ranges, add padding
    const padding = range * 0.2
    displayMin = Math.max(0, min - padding)
    displayMax = max + padding
  } else {
    // For larger ranges
    const padding = range * 0.1
    displayMin = Math.max(0, min - padding)
    displayMax = max + padding
  }
  
  displayRange = displayMax - displayMin

  // Create clean Y-axis labels - fewer for better readability
  const yAxisLabels = []
  const stepCount = 3 // Only 4 levels for cleaner look
  for (let i = 0; i <= stepCount; i++) {
    const value = displayMin + (displayRange * i / stepCount)
    yAxisLabels.push(value.toFixed(range < 1 ? 1 : 0))
  }

  // Get timestamps for X-axis - show fewer points for cleaner look
  const timestamps = data.map(d => {
    if (d.timestamp) {
      const date = new Date(d.timestamp)
      return date.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        hour12: false 
      })
    }
    return ''
  })

  // Show more data points with better distribution
  const targetBars = Math.min(10, values.length) // Show up to 10 bars
  const dataStep = Math.max(1, Math.floor(values.length / targetBars))
  const filteredData = values.filter((_, index) => index % dataStep === 0).slice(0, targetBars)
  const filteredTimestamps = timestamps.filter((_, index) => index % dataStep === 0).slice(0, targetBars)
  
  const keyTimestamps = []
  const timeStep = Math.max(1, Math.floor(filteredTimestamps.length / 3))
  for (let i = 0; i < filteredTimestamps.length; i += timeStep) {
    keyTimestamps.push({ index: i, time: filteredTimestamps[i] })
  }

  return (
    <div className="relative h-full w-full bg-white">
      {/* Compact Y-Axis Labels */}
      <div className="absolute left-0 top-0 h-full w-16 flex flex-col justify-between text-sm text-gray-700 pr-2 font-semibold">
        {yAxisLabels.reverse().map((label, index) => (
          <div key={index} className="flex items-center justify-end">
            <span className="bg-white px-1 py-0.5 rounded shadow-sm text-xs">{label}{unit}</span>
          </div>
        ))}
      </div>

      {/* Compact Chart Area */}
      <div className="ml-16 mr-4 h-full relative bg-gradient-to-b from-gray-50 to-white rounded-lg border border-gray-200">
        {/* Minimal, clean grid lines */}
        <div className="absolute inset-0">
          {[25, 50, 75].map((percent) => (
            <div
              key={percent}
              className="absolute w-full border-t-2 border-gray-300 border-dashed opacity-40"
              style={{ top: `${percent}%` }}
            />
          ))}
        </div>

        {/* Properly sized bars that fit in container */}
        <div className="flex items-end justify-between gap-2 h-full px-4 py-4 relative z-10">
          {filteredData.map((value, index) => {
            const heightPercent = displayRange > 0 ? 
              Math.max(15, ((value - displayMin) / displayRange) * 75) : 15
            
            // Calculate bar width to fit container properly
            const containerWidth = 100 - 8 // Account for padding
            const gapSpace = (filteredData.length - 1) * 0.5 // Gap space in %
            const availableWidth = containerWidth - gapSpace
            const barWidth = Math.min(45, availableWidth / filteredData.length) // Max 45px per bar
            
            return (
              <div key={index} className="flex flex-col items-center group relative" style={{ width: `${barWidth}px` }}>
                <div 
                  className="w-full transition-all duration-300 hover:scale-108 hover:shadow-xl cursor-pointer rounded-t-xl relative overflow-hidden"
                  style={{ 
                    height: `${heightPercent}%`,
                    minHeight: '30px',
                    background: colorScheme.gradient,
                    border: `2px solid ${colorScheme.border}`,
                    borderBottom: 'none',
                    boxShadow: `0 5px 15px ${colorScheme.shadow}, 0 3px 6px rgba(255,255,255,0.1), inset 0 1px 0 rgba(255,255,255,0.6)`
                  }}
                  title={`${value.toFixed(1)}${unit} at ${filteredTimestamps[index]}`}
                >
                  {/* Bright glow effect */}
                  <div 
                    className="absolute inset-0 bg-gradient-to-b from-white via-transparent to-transparent opacity-50"
                  />
                  <div 
                    className="absolute inset-0 bg-gradient-to-r from-transparent via-white to-transparent opacity-30 transform -skew-x-12 group-hover:opacity-40 transition-opacity duration-300"
                    style={{ width: '60%', left: '-60%' }}
                  />
                  {/* Extra shimmer effect */}
                  <div 
                    className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-transparent via-white to-transparent opacity-60"
                  />
                </div>
                
                {/* Enhanced tooltip */}
                <div className="invisible group-hover:visible absolute -top-20 left-1/2 transform -translate-x-1/2 bg-gray-900 text-white text-sm px-4 py-3 rounded-xl shadow-2xl whitespace-nowrap z-30 border-2 border-gray-700">
                  <div className="font-bold text-center text-lg" style={{ color: colorScheme.primary }}>
                    {value.toFixed(1)}{unit}
                  </div>
                  <div className="text-gray-300 text-xs text-center mt-1">{filteredTimestamps[index]}</div>
                  <div className="absolute top-full left-1/2 transform -translate-x-1/2 border-6 border-transparent border-t-gray-900"></div>
                </div>

                {/* Vibrant value labels */}
                <div 
                  className="mt-2 text-sm font-bold text-center px-3 py-1 rounded-full shadow-md border-2"
                  style={{ 
                    borderColor: colorScheme.border,
                    color: colorScheme.border,
                    background: `linear-gradient(135deg, #FFFFFF, ${colorScheme.primary}30)`
                  }}
                >
                  {value.toFixed(1)}{unit}
                </div>
                
                {/* Clean time labels */}
                <div className="mt-1 text-xs text-gray-600 text-center font-medium bg-gray-100 px-2 py-0.5 rounded">
                  {filteredTimestamps[index] ? filteredTimestamps[index].split(':').slice(0,2).join(':') : ''}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Vibrant statistics panel */}
      <div 
        className="absolute top-2 right-2 shadow-xl rounded-xl px-4 py-3 text-sm border-2 z-20" 
        style={{ 
          borderColor: colorScheme.border,
          background: `linear-gradient(135deg, #FFFFFF, ${colorScheme.primary}25, #FFFFFF)`
        }}
      >
        <div className="text-center">
          <div className="text-xs uppercase tracking-wide font-bold" style={{ color: colorScheme.border }}>Current</div>
          <div 
            className="text-2xl font-bold mt-1"
            style={{ 
              color: colorScheme.border,
              textShadow: `0 1px 2px ${colorScheme.shadow}`
            }}
          >
            {filteredData[filteredData.length - 1]?.toFixed(1)}{unit}
          </div>
          <div className="text-xs mt-1 font-medium" style={{ color: colorScheme.primary }}>Latest Reading</div>
        </div>
      </div>

      {/* Vibrant range indicator */}
      <div 
        className="absolute top-2 left-16 px-3 py-2 rounded-lg text-sm font-bold border-2 shadow-lg z-10"
        style={{
          background: `linear-gradient(135deg, #FFFFFF, ${colorScheme.primary}35)`,
          color: colorScheme.border,
          borderColor: colorScheme.border
        }}
      >
        Range: {displayMin.toFixed(0)} - {displayMax.toFixed(0)}{unit}
      </div>
    </div>
  )
}

function ChartCard({ title, icon: Icon, data, unit, color }) {
  console.log(`📈 ChartCard "${title}":`, { dataLength: data?.length, color, unit, hasData: !!data })
  
  const colorClasses = {
    blue: 'bg-blue-400',
    green: 'bg-green-400',
    red: 'bg-red-400',
    orange: 'bg-orange-400',
    purple: 'bg-purple-400'
  }

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-100 p-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 bg-gray-50 rounded-lg">
          <Icon className="w-5 h-5 text-gray-600" />
        </div>
        <div className="flex-1">
          <h4 className="text-lg font-semibold text-gray-900">{title}</h4>
          <p className="text-sm text-gray-500">{data?.length || 0} data points</p>
        </div>
      </div>
      
      <div className="h-48 border border-gray-100 rounded-lg bg-gray-50 p-2 relative">
        {data && data.length > 0 ? (
          <MiniChart data={data} color={colorClasses[color]} unit={unit} />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-500">
            <div className="text-center">
              <LineChart className="w-8 h-8 mx-auto mb-2 text-gray-300" />
              <p className="text-sm">No chart data</p>
              <p className="text-xs text-gray-400">Check console for details</p>
            </div>
          </div>
        )}
        
        {/* Test bar to verify rendering - removed for production */}
      </div>
    </div>
  )
}

function MiniChart({ data, color, unit }) {
  console.log('🎯 MiniChart received:', { 
    dataLength: data?.length, 
    firstPoint: data?.[0], 
    color, 
    unit,
    dataType: typeof data?.[0]
  })
  
  if (!data || data.length === 0) {
    console.log('⚠️ MiniChart: No data to display')
    return (
      <div className="flex items-center justify-center h-full text-gray-500">
        <div className="text-center">
          <LineChart className="w-8 h-8 mx-auto mb-2 text-gray-300" />
          <p className="text-sm">No data points</p>
        </div>
      </div>
    )
  }

  // Extract values from timestamp-value objects
  const values = data.map(d => {
    const val = typeof d === 'object' ? (d.value || 0) : d
    return val
  })
  
  console.log('📊 Extracted values:', values.slice(0, 5), '... total:', values.length)
  
  const max = Math.max(...values, 1)
  const min = Math.min(...values)
  const range = max - min
  
  console.log('📈 Chart stats:', { max, min, range })

  // Create Y-axis labels
  const yAxisLabels = []
  const stepCount = 4
  for (let i = 0; i <= stepCount; i++) {
    const value = min + (range * i / stepCount)
    yAxisLabels.push(value.toFixed(1))
  }

  // Get timestamps for X-axis (last 20 points)
  const displayData = data.slice(-20)
  const timestamps = displayData.map(d => {
    if (d.timestamp) {
      const date = new Date(d.timestamp)
      return date.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit',
        hour12: false 
      })
    }
    return ''
  })

  return (
    <div className="relative h-full w-full">
      {/* Y-Axis Labels */}
      <div className="absolute left-0 top-0 h-full w-12 flex flex-col justify-between text-xs text-gray-500 pr-2">
        {yAxisLabels.reverse().map((label, index) => (
          <div key={index} className="flex items-center justify-end h-4">
            <span>{label}{unit}</span>
          </div>
        ))}
      </div>

      {/* Chart Area with Grid */}
      <div className="ml-12 mr-8 h-full relative">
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
        <div className="flex items-end justify-between gap-1 h-full px-1 relative z-10">
          {values.slice(-20).map((value, index) => {
            const height = max > 0 ? Math.max(4, ((value - min) / range) * 100) : 4
            
            return (
              <div key={index} className="flex flex-col items-center gap-1 flex-1 min-w-[4px] group">
                <div 
                  className={`w-full ${color} rounded-t transition-all hover:opacity-80 cursor-pointer hover:scale-105`}
                  style={{ 
                    height: `${height}%`,
                    minHeight: '4px',
                    backgroundColor: color.includes('bg-') ? undefined : color
                  }}
                  title={`Value: ${value.toFixed(2)}${unit}\nTime: ${timestamps[index] || 'N/A'}`}
                />
                {/* Value label on hover */}
                <div className="invisible group-hover:visible absolute -top-8 bg-gray-800 text-white text-xs px-2 py-1 rounded whitespace-nowrap z-20">
                  {value.toFixed(1)}{unit}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* X-Axis Labels */}
      <div className="absolute bottom-0 left-12 right-8 h-6 flex justify-between text-xs text-gray-500">
        {timestamps.filter((_, index) => index % 4 === 0).map((time, index) => (
          <span key={index} className="transform -rotate-45 origin-top-left">
            {time}
          </span>
        ))}
      </div>

      {/* Current Value Indicator */}
      <div className="absolute top-2 right-2 bg-white shadow-md rounded px-2 py-1 text-sm font-semibold border">
        <span className="text-gray-600">Current: </span>
        <span className={`${color.includes('blue') ? 'text-blue-600' : color.includes('green') ? 'text-green-600' : color.includes('orange') ? 'text-orange-600' : 'text-gray-600'}`}>
          {values[values.length - 1]?.toFixed(1)}{unit}
        </span>
      </div>
    </div>
  )
}

function formatBytes(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i]
}

export default DetailedMonitoring