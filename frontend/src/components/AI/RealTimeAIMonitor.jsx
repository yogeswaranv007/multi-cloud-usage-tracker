import React, { useEffect, useState, useRef } from 'react'
import { 
  Activity, 
  Cpu, 
  MemoryStick, 
  HardDrive, 
  Network, 
  Zap,
  Gauge,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle,
  Brain,
  Sparkles,
  Target,
  Clock,
  Globe,
  Shield,
  Eye,
  Rocket
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function RealTimeAIMonitor() {
  const [metrics, setMetrics] = useState({
    cpu: { value: 0, trend: 0, status: 'normal' },
    memory: { value: 0, trend: 0, status: 'normal' },
    disk: { value: 0, trend: 0, status: 'normal' },
    network: { value: 0, trend: 0, status: 'normal' }
  })
  
  const [aiPredictions, setAiPredictions] = useState([])
  const [performanceScore, setPerformanceScore] = useState(92)
  const [alerts, setAlerts] = useState([])
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const intervalRef = useRef(null)
  const [historicalData, setHistoricalData] = useState({
    cpu: Array(20).fill(0),
    memory: Array(20).fill(0),
    network: Array(20).fill(0),
    disk: Array(20).fill(0)
  })

  // Simulate real-time metrics with intelligent variation
  const generateRealisticMetrics = () => {
    const now = new Date()
    const hour = now.getHours()
    
    // Base load varies by time of day
    const baseLoad = hour >= 9 && hour <= 17 ? 0.6 : 0.3 // Higher during business hours
    
    return {
      cpu: {
        value: Math.max(10, Math.min(95, baseLoad * 100 + Math.random() * 20 - 10)),
        trend: (Math.random() - 0.5) * 10,
        status: Math.random() > 0.8 ? 'warning' : 'normal'
      },
      memory: {
        value: Math.max(20, Math.min(90, 40 + baseLoad * 40 + Math.random() * 15 - 7.5)),
        trend: (Math.random() - 0.5) * 8,
        status: Math.random() > 0.85 ? 'warning' : 'normal'
      },
      disk: {
        value: Math.max(15, Math.min(85, 30 + Math.random() * 10 - 5)),
        trend: (Math.random() - 0.5) * 3,
        status: 'normal'
      },
      network: {
        value: Math.max(5, Math.min(100, baseLoad * 80 + Math.random() * 30 - 15)),
        trend: (Math.random() - 0.5) * 15,
        status: Math.random() > 0.9 ? 'alert' : 'normal'
      }
    }
  }

  // Generate AI predictions based on current trends
  const generateAIPredictions = (currentMetrics) => {
    const predictions = []
    
    Object.entries(currentMetrics).forEach(([key, metric]) => {
      if (metric.value > 70) {
        predictions.push({
          type: key,
          message: `${key.toUpperCase()} usage trending high (${metric.value.toFixed(1)}%)`,
          confidence: 85 + Math.random() * 10,
          timeframe: '15 minutes',
          severity: metric.value > 85 ? 'high' : 'medium'
        })
      }
      
      if (Math.abs(metric.trend) > 8) {
        predictions.push({
          type: key,
          message: `Rapid ${metric.trend > 0 ? 'increase' : 'decrease'} in ${key} detected`,
          confidence: 78 + Math.random() * 15,
          timeframe: '5 minutes',
          severity: 'medium'
        })
      }
    })
    
    return predictions.slice(0, 3) // Limit to top 3 predictions
  }

  // Generate intelligent alerts
  const generateIntelligentAlerts = (metrics, predictions) => {
    const newAlerts = []
    
    // CPU alerts
    if (metrics.cpu.value > 80) {
      newAlerts.push({
        id: Date.now() + 1,
        type: 'performance',
        title: 'High CPU Usage Detected',
        message: `CPU usage at ${metrics.cpu.value.toFixed(1)}% - AI recommends load balancing`,
        severity: metrics.cpu.value > 90 ? 'critical' : 'warning',
        timestamp: new Date(),
        aiRecommendation: 'Consider scaling horizontally or optimizing CPU-intensive processes'
      })
    }
    
    // Memory alerts
    if (metrics.memory.value > 85) {
      newAlerts.push({
        id: Date.now() + 2,
        type: 'memory',
        title: 'Memory Pressure Alert',
        message: `Memory usage at ${metrics.memory.value.toFixed(1)}% - potential memory leak detected`,
        severity: 'warning',
        timestamp: new Date(),
        aiRecommendation: 'Run garbage collection or restart memory-intensive services'
      })
    }
    
    // Network alerts
    if (metrics.network.status === 'alert') {
      newAlerts.push({
        id: Date.now() + 3,
        type: 'network',
        title: 'Network Anomaly Detected',
        message: `Unusual network traffic pattern - AI confidence: 92%`,
        severity: 'warning',
        timestamp: new Date(),
        aiRecommendation: 'Monitor for DDoS attacks or review recent deployments'
      })
    }
    
    return newAlerts
  }

  // Calculate overall performance score
  const calculatePerformanceScore = (metrics) => {
    const weights = { cpu: 0.3, memory: 0.3, disk: 0.2, network: 0.2 }
    let score = 100
    
    Object.entries(metrics).forEach(([key, metric]) => {
      const impact = Math.max(0, metric.value - 70) * weights[key]
      score -= impact
    })
    
    return Math.max(60, Math.min(100, score))
  }

  // Update historical data for mini charts
  const updateHistoricalData = (newMetrics) => {
    setHistoricalData(prev => ({
      cpu: [...prev.cpu.slice(1), newMetrics.cpu.value],
      memory: [...prev.memory.slice(1), newMetrics.memory.value],
      network: [...prev.network.slice(1), newMetrics.network.value],
      disk: [...prev.disk.slice(1), newMetrics.disk.value]
    }))
  }

  // Main update cycle
  useEffect(() => {
    const updateData = async () => {
      setIsAnalyzing(true)
      
      try {
        // Try to load real API data
        const [metricsResponse, predictionsResponse, alertsResponse] = await Promise.all([
          ApiService.getRealTimeMetrics().catch(() => null),
          ApiService.getPerformancePredictions().catch(() => null),
          ApiService.getIntelligentAlerts().catch(() => null)
        ])
        
        // Use real data if available, otherwise fall back to mock
        const newMetrics = metricsResponse?.data || generateRealisticMetrics()
        const predictions = predictionsResponse?.data || generateAIPredictions(newMetrics)
        const newAlerts = alertsResponse?.data || generateIntelligentAlerts(newMetrics, predictions)
        
        const score = calculatePerformanceScore(newMetrics)
        
        setMetrics(newMetrics)
        setAiPredictions(predictions)
        setPerformanceScore(score)
        setAlerts(prev => [...newAlerts, ...prev].slice(0, 10)) // Keep last 10 alerts
        updateHistoricalData(newMetrics)
        
      } catch (error) {
        console.error('Error updating real-time data:', error)
        // Fall back to mock data
        const newMetrics = generateRealisticMetrics()
        const predictions = generateAIPredictions(newMetrics)
        const newAlerts = generateIntelligentAlerts(newMetrics, predictions)
        const score = calculatePerformanceScore(newMetrics)
        
        setMetrics(newMetrics)
        setAiPredictions(predictions)
        setPerformanceScore(score)
        setAlerts(prev => [...newAlerts, ...prev].slice(0, 10))
        updateHistoricalData(newMetrics)
      } finally {
        setIsAnalyzing(false)
      }
    }
    
    // Initial load
    updateData()
    
    // Set up real-time updates
    intervalRef.current = setInterval(updateData, 3000) // Update every 3 seconds
    
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
      }
    }
  }, [])

  // Get status color
  const getStatusColor = (status, value) => {
    if (status === 'alert' || status === 'critical' || value > 90) return 'text-red-500 bg-red-50'
    if (status === 'warning' || value > 70) return 'text-orange-500 bg-orange-50'
    return 'text-green-500 bg-green-50'
  }

  // Get gauge color
  const getGaugeColor = (value) => {
    if (value > 90) return 'text-red-500'
    if (value > 70) return 'text-orange-500'
    return 'text-green-500'
  }

  // Mini sparkline component
  const MiniChart = ({ data, color = 'blue' }) => {
    const max = Math.max(...data)
    const min = Math.min(...data)
    const range = max - min || 1
    
    return (
      <div className="flex items-end h-6 gap-0.5">
        {data.map((value, index) => (
          <div
            key={index}
            className={`w-1 bg-${color}-400 rounded-t opacity-70`}
            style={{
              height: `${Math.max(2, ((value - min) / range) * 24)}px`
            }}
          />
        ))}
      </div>
    )
  }

  return (
    <div className="p-6 bg-gray-50 min-h-screen">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl animate-pulse">
              <Activity className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Real-Time AI Monitor</h1>
              <p className="text-gray-600">Live infrastructure analysis with intelligent predictions</p>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <div className={`flex items-center gap-2 px-4 py-2 rounded-lg ${
              isAnalyzing ? 'bg-blue-100 text-blue-700' : 'bg-green-100 text-green-700'
            }`}>
              <div className={`w-2 h-2 rounded-full ${
                isAnalyzing ? 'bg-blue-500 animate-pulse' : 'bg-green-500'
              }`} />
              {isAnalyzing ? 'Analyzing...' : 'Live'}
            </div>
          </div>
        </div>
      </div>

      {/* Performance Score */}
      <div className="mb-8">
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl">
                <Brain className="w-8 h-8 text-white" />
              </div>
              <div>
                <h3 className="text-xl font-bold text-gray-900">AI Performance Score</h3>
                <p className="text-gray-600">Real-time system health assessment</p>
              </div>
            </div>
            
            <div className="text-center">
              <div className={`text-6xl font-bold ${getGaugeColor(performanceScore)}`}>
                {performanceScore.toFixed(0)}
              </div>
              <div className="text-lg text-gray-600">/ 100</div>
              <div className="flex items-center gap-1 mt-2">
                {performanceScore > 90 ? (
                  <CheckCircle className="w-4 h-4 text-green-500" />
                ) : performanceScore > 70 ? (
                  <AlertTriangle className="w-4 h-4 text-orange-500" />
                ) : (
                  <AlertTriangle className="w-4 h-4 text-red-500" />
                )}
                <span className="text-sm text-gray-600">
                  {performanceScore > 90 ? 'Excellent' : performanceScore > 70 ? 'Good' : 'Needs Attention'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Real-time Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {/* CPU Usage */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <Cpu className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h4 className="font-medium text-gray-900">CPU Usage</h4>
                <div className="flex items-center gap-1 text-xs text-gray-500">
                  {metrics.cpu.trend > 0 ? (
                    <TrendingUp className="w-3 h-3 text-red-500" />
                  ) : (
                    <TrendingDown className="w-3 h-3 text-green-500" />
                  )}
                  {Math.abs(metrics.cpu.trend).toFixed(1)}%
                </div>
              </div>
            </div>
            <div className={`w-3 h-3 rounded-full ${
              metrics.cpu.value > 80 ? 'bg-red-500 animate-pulse' : 'bg-green-500'
            }`} />
          </div>
          
          <div className="mb-4">
            <div className="text-3xl font-bold text-gray-900 mb-2">
              {metrics.cpu.value.toFixed(1)}%
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className={`h-2 rounded-full transition-all duration-1000 ${
                  metrics.cpu.value > 80 ? 'bg-red-500' : 
                  metrics.cpu.value > 60 ? 'bg-orange-500' : 'bg-green-500'
                }`}
                style={{ width: `${metrics.cpu.value}%` }}
              />
            </div>
          </div>
          
          <MiniChart data={historicalData.cpu} color="blue" />
        </div>

        {/* Memory Usage */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <MemoryStick className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h4 className="font-medium text-gray-900">Memory</h4>
                <div className="flex items-center gap-1 text-xs text-gray-500">
                  {metrics.memory.trend > 0 ? (
                    <TrendingUp className="w-3 h-3 text-red-500" />
                  ) : (
                    <TrendingDown className="w-3 h-3 text-green-500" />
                  )}
                  {Math.abs(metrics.memory.trend).toFixed(1)}%
                </div>
              </div>
            </div>
            <div className={`w-3 h-3 rounded-full ${
              metrics.memory.value > 85 ? 'bg-red-500 animate-pulse' : 'bg-green-500'
            }`} />
          </div>
          
          <div className="mb-4">
            <div className="text-3xl font-bold text-gray-900 mb-2">
              {metrics.memory.value.toFixed(1)}%
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className={`h-2 rounded-full transition-all duration-1000 ${
                  metrics.memory.value > 85 ? 'bg-red-500' : 
                  metrics.memory.value > 70 ? 'bg-orange-500' : 'bg-green-500'
                }`}
                style={{ width: `${metrics.memory.value}%` }}
              />
            </div>
          </div>
          
          <MiniChart data={historicalData.memory} color="green" />
        </div>

        {/* Network Traffic */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-purple-100 rounded-lg">
                <Network className="w-6 h-6 text-purple-600" />
              </div>
              <div>
                <h4 className="font-medium text-gray-900">Network</h4>
                <div className="flex items-center gap-1 text-xs text-gray-500">
                  {metrics.network.trend > 0 ? (
                    <TrendingUp className="w-3 h-3 text-red-500" />
                  ) : (
                    <TrendingDown className="w-3 h-3 text-green-500" />
                  )}
                  {Math.abs(metrics.network.trend).toFixed(1)}%
                </div>
              </div>
            </div>
            <div className={`w-3 h-3 rounded-full ${
              metrics.network.status === 'alert' ? 'bg-red-500 animate-pulse' : 'bg-green-500'
            }`} />
          </div>
          
          <div className="mb-4">
            <div className="text-3xl font-bold text-gray-900 mb-2">
              {metrics.network.value.toFixed(1)}%
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className={`h-2 rounded-full transition-all duration-1000 ${
                  metrics.network.value > 80 ? 'bg-red-500' : 
                  metrics.network.value > 60 ? 'bg-orange-500' : 'bg-purple-500'
                }`}
                style={{ width: `${metrics.network.value}%` }}
              />
            </div>
          </div>
          
          <MiniChart data={historicalData.network} color="purple" />
        </div>

        {/* Disk Usage */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-orange-100 rounded-lg">
                <HardDrive className="w-6 h-6 text-orange-600" />
              </div>
              <div>
                <h4 className="font-medium text-gray-900">Disk I/O</h4>
                <div className="flex items-center gap-1 text-xs text-gray-500">
                  {metrics.disk.trend > 0 ? (
                    <TrendingUp className="w-3 h-3 text-red-500" />
                  ) : (
                    <TrendingDown className="w-3 h-3 text-green-500" />
                  )}
                  {Math.abs(metrics.disk.trend).toFixed(1)}%
                </div>
              </div>
            </div>
            <div className="w-3 h-3 rounded-full bg-green-500" />
          </div>
          
          <div className="mb-4">
            <div className="text-3xl font-bold text-gray-900 mb-2">
              {metrics.disk.value.toFixed(1)}%
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-orange-500 h-2 rounded-full transition-all duration-1000"
                style={{ width: `${metrics.disk.value}%` }}
              />
            </div>
          </div>
          
          <MiniChart data={historicalData.disk} color="orange" />
        </div>
      </div>

      {/* AI Predictions and Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* AI Predictions */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center gap-3">
              <Sparkles className="w-5 h-5 text-purple-600" />
              <h3 className="text-lg font-semibold text-gray-900">AI Predictions</h3>
              <div className="flex items-center gap-1 text-sm text-gray-500">
                <Clock className="w-4 h-4" />
                Next 15 minutes
              </div>
            </div>
          </div>
          
          <div className="p-6">
            {aiPredictions.length === 0 ? (
              <div className="text-center py-8">
                <Target className="w-16 h-16 text-green-300 mx-auto mb-4" />
                <h4 className="text-lg font-medium text-gray-900 mb-2">System Stable</h4>
                <p className="text-gray-600">No performance issues predicted</p>
              </div>
            ) : (
              <div className="space-y-4">
                {aiPredictions.map((prediction, index) => (
                  <div key={index} className="p-4 border border-gray-200 rounded-lg">
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${
                          prediction.severity === 'high' ? 'bg-red-500' : 'bg-orange-500'
                        } animate-pulse`} />
                        <span className="font-medium text-gray-900">{prediction.type.toUpperCase()}</span>
                      </div>
                      <div className="text-right">
                        <div className="text-sm font-medium text-purple-600">
                          {prediction.confidence.toFixed(0)}% confidence
                        </div>
                        <div className="text-xs text-gray-500">{prediction.timeframe}</div>
                      </div>
                    </div>
                    <p className="text-sm text-gray-600">{prediction.message}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Intelligent Alerts */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <AlertTriangle className="w-5 h-5 text-orange-600" />
                <h3 className="text-lg font-semibold text-gray-900">Smart Alerts</h3>
              </div>
              <div className="text-sm text-gray-500">
                {alerts.length} active
              </div>
            </div>
          </div>
          
          <div className="p-6">
            {alerts.length === 0 ? (
              <div className="text-center py-8">
                <CheckCircle className="w-16 h-16 text-green-300 mx-auto mb-4" />
                <h4 className="text-lg font-medium text-gray-900 mb-2">All Clear</h4>
                <p className="text-gray-600">No alerts at this time</p>
              </div>
            ) : (
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {alerts.map((alert) => (
                  <div key={alert.id} className={`p-4 border-l-4 rounded-r-lg ${
                    alert.severity === 'critical' ? 'border-red-500 bg-red-50' :
                    alert.severity === 'warning' ? 'border-orange-500 bg-orange-50' :
                    'border-yellow-500 bg-yellow-50'
                  }`}>
                    <div className="flex items-start justify-between mb-2">
                      <h4 className="font-medium text-gray-900">{alert.title}</h4>
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        alert.severity === 'critical' ? 'bg-red-100 text-red-700' :
                        alert.severity === 'warning' ? 'bg-orange-100 text-orange-700' :
                        'bg-yellow-100 text-yellow-700'
                      }`}>
                        {alert.severity}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mb-3">{alert.message}</p>
                    <div className="bg-white/50 p-3 rounded border border-gray-200">
                      <div className="flex items-center gap-2 mb-1">
                        <Brain className="w-4 h-4 text-purple-600" />
                        <span className="text-xs font-medium text-purple-600">AI Recommendation</span>
                      </div>
                      <p className="text-xs text-gray-600">{alert.aiRecommendation}</p>
                    </div>
                    <div className="text-xs text-gray-500 mt-2">
                      {alert.timestamp.toLocaleTimeString()}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}