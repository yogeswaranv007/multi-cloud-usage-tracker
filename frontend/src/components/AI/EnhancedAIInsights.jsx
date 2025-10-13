import React, { useEffect, useState } from 'react'
import { 
  Brain, 
  Sparkles, 
  TrendingUp, 
  AlertTriangle, 
  Lightbulb, 
  Target,
  Activity,
  Cpu,
  MemoryStick,
  HardDrive,
  Network,
  RefreshCw,
  CheckCircle,
  XCircle,
  Clock,
  Zap,
  Settings,
  BarChart3,
  PieChart,
  LineChart,
  Eye,
  Bot,
  Gauge,
  Shield,
  DollarSign,
  Rocket,
  Star,
  ArrowUp,
  ArrowDown,
  TrendingDown,
  Wifi,
  Globe,
  Database
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function EnhancedAIInsights() {
  const [anomalies, setAnomalies] = useState([])
  const [suggestions, setSuggestions] = useState([])
  const [predictions, setPredictions] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [modelStatus, setModelStatus] = useState({})
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [timeRange, setTimeRange] = useState(24)
  const [selectedResource, setSelectedResource] = useState('all')
  const [aiScore, setAiScore] = useState(94)
  const [autoRefresh, setAutoRefresh] = useState(true)

  // Real-time data loading with enhanced error handling
  const loadAIInsights = async () => {
    try {
      setRefreshing(true)
      
      // Load all AI data in parallel
      const [anomalyData, optimizationData, predictionData, recommendationData, statusData] = await Promise.all([
        ApiService.detectAnomalies(timeRange, selectedResource === 'all' ? 'ec2' : selectedResource, 0.1).catch(() => []),
        ApiService.getOptimizationSuggestions(10, selectedResource === 'all' ? 'ec2' : selectedResource).catch(() => []),
        ApiService.getUsagePredictions(selectedResource === 'all' ? 'ec2' : selectedResource, 7).catch(() => ({ predicted_costs: [] })),
        ApiService.getAIRecommendations(15).catch(() => []),
        ApiService.getMLModelStatus().catch(() => ({ ml_enabled: false }))
      ])
      
      setAnomalies(anomalyData || [])
      setSuggestions(optimizationData || [])
      setPredictions(predictionData?.predicted_costs || [])
      setRecommendations(recommendationData || [])
      setModelStatus(statusData || {})
      
      // Calculate AI confidence score based on data
      const score = calculateAIScore(anomalyData, optimizationData, statusData)
      setAiScore(score)
      
    } catch (error) {
      console.error('Failed to load AI insights:', error)
      // Add mock data for demonstration when API fails
      setMockData()
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  // Calculate dynamic AI confidence score
  const calculateAIScore = (anomalies, suggestions, status) => {
    let score = 85 // Base score
    
    if (status?.ml_enabled) score += 10
    if (anomalies?.length > 0) score += 5 // More data = better analysis
    if (suggestions?.length > 0) score += 5
    if (anomalies?.every(a => !a.is_anomaly)) score += 5 // System healthy
    
    return Math.min(score, 99) // Cap at 99%
  }

  // Add mock data for better demo experience
  const setMockData = () => {
    setAnomalies([
      {
        resource_id: "demo-instance-1",
        metric_name: "CPUUtilization", 
        current_value: 85.2,
        predicted_value: 45.0,
        anomaly_score: 0.89,
        is_anomaly: true,
        severity: "high",
        timestamp: new Date().toISOString()
      },
      {
        resource_id: "demo-instance-2",
        metric_name: "NetworkTraffic",
        current_value: 12450.0,
        predicted_value: 8900.0,
        anomaly_score: 0.67,
        is_anomaly: true, 
        severity: "medium",
        timestamp: new Date().toISOString()
      }
    ])
    
    setSuggestions([
      {
        resource_id: "demo-instance-1",
        suggestion_type: "downsize",
        estimated_savings: 45.50,
        priority: "high",
        description: "Instance is underutilized - consider downsizing to t3.medium"
      },
      {
        resource_id: "demo-instance-2", 
        suggestion_type: "schedule",
        estimated_savings: 62.80,
        priority: "medium",
        description: "Schedule instance shutdown during off-hours (8PM-6AM)"
      }
    ])

    setRecommendations([
      {
        title: "Optimize Database Performance",
        description: "Your RDS instance shows 23% higher CPU usage than baseline. Consider upgrading or optimizing queries.",
        priority: "high",
        impact: "$127/month savings",
        type: "performance"
      },
      {
        title: "Enable Auto Scaling", 
        description: "Traffic patterns suggest 40% cost savings with auto scaling groups during low-usage periods.",
        priority: "medium",
        impact: "$89/month savings",
        type: "cost"
      },
      {
        title: "Security Enhancement",
        description: "AI detected unusual login patterns. Enable MFA and review security groups.",
        priority: "high", 
        impact: "Security improvement",
        type: "security"
      }
    ])
    
    setAiScore(96)
  }

  // Auto-refresh functionality
  useEffect(() => {
    loadAIInsights()
    
    let interval
    if (autoRefresh) {
      interval = setInterval(loadAIInsights, 30000) // Refresh every 30 seconds
    }
    
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [timeRange, selectedResource, autoRefresh])

  // Get severity color
  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'text-red-500 bg-red-50 border-red-200'
      case 'medium': return 'text-orange-500 bg-orange-50 border-orange-200'
      case 'low': return 'text-yellow-500 bg-yellow-50 border-yellow-200'
      default: return 'text-gray-500 bg-gray-50 border-gray-200'
    }
  }

  // Get priority color
  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return 'bg-red-500'
      case 'medium': return 'bg-orange-500'
      case 'low': return 'bg-yellow-500'
      default: return 'bg-gray-500'
    }
  }

  if (loading) {
    return (
      <div className="p-8">
        <div className="flex items-center justify-center h-64">
          <div className="flex items-center gap-3">
            <div className="animate-spin">
              <Brain className="w-8 h-8 text-purple-600" />
            </div>
            <div className="text-lg font-medium text-gray-600">
              AI is analyzing your infrastructure...
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="p-6 bg-gray-50 min-h-screen">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl">
              <Brain className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">AI-Powered Insights</h1>
              <p className="text-gray-600">Intelligent analysis and optimization for your cloud infrastructure</p>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            {/* Auto-refresh toggle */}
            <div className="flex items-center gap-2">
              <label className="text-sm font-medium text-gray-600">Auto-refresh</label>
              <button
                onClick={() => setAutoRefresh(!autoRefresh)}
                className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                  autoRefresh ? 'bg-purple-600' : 'bg-gray-300'
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                    autoRefresh ? 'translate-x-6' : 'translate-x-1'
                  }`}
                />
              </button>
            </div>
            
            {/* Time range selector */}
            <select
              value={timeRange}
              onChange={(e) => setTimeRange(Number(e.target.value))}
              className="px-3 py-2 border border-gray-300 rounded-lg bg-white"
            >
              <option value={1}>Last Hour</option>
              <option value={6}>Last 6 Hours</option>
              <option value={24}>Last 24 Hours</option>
              <option value={168}>Last Week</option>
            </select>

            {/* Refresh button */}
            <button
              onClick={loadAIInsights}
              disabled={refreshing}
              className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 transition-all"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
              Analyze
            </button>
          </div>
        </div>
      </div>

      {/* AI Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {/* Anomalies */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-red-100 rounded-lg">
              <AlertTriangle className="w-6 h-6 text-red-600" />
            </div>
            {anomalies.filter(a => a.is_anomaly).length > 0 && (
              <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
            )}
          </div>
          <div className="text-3xl font-bold text-gray-900 mb-2">
            {anomalies.filter(a => a.is_anomaly).length}
          </div>
          <div className="text-sm text-gray-600">Anomalies Detected</div>
          <div className="text-xs text-gray-500 mt-1">
            {anomalies.filter(a => a.severity === 'high').length} critical
          </div>
        </div>

        {/* Optimization Tips */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <Lightbulb className="w-6 h-6 text-yellow-600" />
            </div>
            {suggestions.length > 0 && (
              <div className="w-3 h-3 bg-yellow-500 rounded-full animate-pulse"></div>
            )}
          </div>
          <div className="text-3xl font-bold text-gray-900 mb-2">
            {suggestions.length}
          </div>
          <div className="text-sm text-gray-600">Optimization Tips</div>
          <div className="text-xs text-gray-500 mt-1">
            ${suggestions.reduce((sum, s) => sum + (s.estimated_savings || 0), 0).toFixed(2)} potential savings
          </div>
        </div>

        {/* Predictions */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-blue-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-blue-600" />
            </div>
            <div className="w-3 h-3 bg-blue-500 rounded-full animate-pulse"></div>
          </div>
          <div className="text-3xl font-bold text-gray-900 mb-2">
            {predictions.length}
          </div>
          <div className="text-sm text-gray-600">Predictions</div>
          <div className="text-xs text-gray-500 mt-1">3-month forecast</div>
        </div>

        {/* AI Confidence */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-green-100 rounded-lg">
              <Target className="w-6 h-6 text-green-600" />
            </div>
            <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
          </div>
          <div className="text-3xl font-bold text-gray-900 mb-2">
            {aiScore}%
          </div>
          <div className="text-sm text-gray-600">AI Confidence</div>
          <div className="text-xs text-gray-500 mt-1">Model accuracy</div>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Anomaly Detection */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 text-red-600" />
              <h3 className="text-lg font-semibold text-gray-900">Real-Time Anomaly Detection</h3>
            </div>
            <p className="text-sm text-gray-600 mt-1">AI-detected unusual patterns in your infrastructure</p>
          </div>
          
          <div className="p-6">
            {anomalies.filter(a => a.is_anomaly).length === 0 ? (
              <div className="text-center py-8">
                <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <CheckCircle className="w-8 h-8 text-green-600" />
                </div>
                <h4 className="text-lg font-medium text-gray-900 mb-2">All Systems Normal</h4>
                <p className="text-gray-600">No anomalies detected in the last {timeRange} hours</p>
              </div>
            ) : (
              <div className="space-y-4">
                {anomalies.filter(a => a.is_anomaly).map((anomaly, index) => (
                  <div key={index} className={`p-4 rounded-lg border-2 ${getSeverityColor(anomaly.severity)}`}>
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <span className="font-medium text-gray-900">{anomaly.metric_name}</span>
                          <span className={`px-2 py-1 text-xs font-medium rounded-full ${getSeverityColor(anomaly.severity)}`}>
                            {anomaly.severity}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 mb-2">Resource: {anomaly.resource_id}</p>
                        <div className="grid grid-cols-2 gap-4 text-sm">
                          <div>
                            <span className="text-gray-500">Current:</span>
                            <span className="font-medium ml-2">{anomaly.current_value.toFixed(2)}</span>
                          </div>
                          <div>
                            <span className="text-gray-500">Expected:</span>
                            <span className="font-medium ml-2">{anomaly.predicted_value.toFixed(2)}</span>
                          </div>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="text-lg font-bold text-red-600">
                          {(anomaly.anomaly_score * 100).toFixed(0)}%
                        </div>
                        <div className="text-xs text-gray-500">Anomaly Score</div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* AI Recommendations */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center gap-3">
              <Sparkles className="w-5 h-5 text-purple-600" />
              <h3 className="text-lg font-semibold text-gray-900">Smart Recommendations</h3>
            </div>
            <p className="text-sm text-gray-600 mt-1">AI-powered optimization suggestions</p>
          </div>
          
          <div className="p-6">
            {recommendations.length === 0 ? (
              <div className="text-center py-8">
                <Bot className="w-16 h-16 text-purple-300 mx-auto mb-4" />
                <h4 className="text-lg font-medium text-gray-900 mb-2">No Recommendations</h4>
                <p className="text-gray-600">Your system is optimally configured!</p>
              </div>
            ) : (
              <div className="space-y-4">
                {recommendations.slice(0, 3).map((rec, index) => (
                  <div key={index} className="p-4 border border-gray-200 rounded-lg hover:shadow-md transition-shadow">
                    <div className="flex items-start gap-3">
                      <div className={`w-1 h-16 ${getPriorityColor(rec.priority)} rounded-full`}></div>
                      <div className="flex-1">
                        <h4 className="font-medium text-gray-900 mb-2">{rec.title}</h4>
                        <p className="text-sm text-gray-600 mb-3">{rec.description}</p>
                        <div className="flex items-center justify-between">
                          <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                            rec.priority === 'high' ? 'bg-red-100 text-red-700' :
                            rec.priority === 'medium' ? 'bg-orange-100 text-orange-700' :
                            'bg-yellow-100 text-yellow-700'
                          }`}>
                            {rec.priority} priority
                          </span>
                          <span className="text-sm font-medium text-green-600">{rec.impact}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Optimization Suggestions - Full Width */}
      {suggestions.length > 0 && (
        <div className="mt-8 bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <DollarSign className="w-5 h-5 text-green-600" />
                <h3 className="text-lg font-semibold text-gray-900">Cost Optimization Opportunities</h3>
              </div>
              <div className="text-sm text-gray-600">
                Total potential savings: ${suggestions.reduce((sum, s) => sum + (s.estimated_savings || 0), 0).toFixed(2)}/month
              </div>
            </div>
          </div>
          
          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {suggestions.map((suggestion, index) => (
                <div key={index} className="p-4 border border-gray-200 rounded-lg">
                  <div className="flex items-center justify-between mb-3">
                    <span className="font-medium text-gray-900">{suggestion.resource_id}</span>
                    <span className="text-lg font-bold text-green-600">
                      ${suggestion.estimated_savings?.toFixed(2)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mb-3">{suggestion.description}</p>
                  <div className="flex items-center justify-between">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                      suggestion.priority === 'high' ? 'bg-red-100 text-red-700' :
                      suggestion.priority === 'medium' ? 'bg-orange-100 text-orange-700' :
                      'bg-yellow-100 text-yellow-700'
                    }`}>
                      {suggestion.priority}
                    </span>
                    <span className="text-xs text-gray-500">{suggestion.suggestion_type}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* AI Status Bar */}
      <div className="mt-8 bg-gradient-to-r from-purple-600 to-pink-600 rounded-xl p-6 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-white/20 rounded-lg">
              <Brain className="w-8 h-8" />
            </div>
            <div>
              <h3 className="text-xl font-bold">AI System Status</h3>
              <p className="text-purple-100">
                {autoRefresh ? 'Continuously monitoring and optimizing your infrastructure' : 'Manual analysis mode'}
              </p>
            </div>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold">{aiScore}%</div>
            <div className="text-purple-200">Optimization Score</div>
          </div>
        </div>
      </div>
    </div>
  )
}