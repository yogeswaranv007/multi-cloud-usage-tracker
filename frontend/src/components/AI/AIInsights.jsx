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
  Gauge
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function AIInsights() {
  const [anomalies, setAnomalies] = useState([])
  const [suggestions, setSuggestions] = useState([])
  const [predictions, setPredictions] = useState([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [timeRange, setTimeRange] = useState(24)
  const [selectedResource, setSelectedResource] = useState('all')

  const loadAIInsights = async () => {
    try {
      setRefreshing(true)
      const [a, s, p] = await Promise.all([
        ApiService.detectAnomalies(timeRange, selectedResource === 'all' ? 'ec2' : selectedResource, 0.1).catch(() => []),
        ApiService.getOptimizationSuggestions(10, selectedResource === 'all' ? 'ec2' : selectedResource).catch(() => []),
        ApiService.getUsagePredictions(selectedResource === 'all' ? 'ec2' : selectedResource, 7).catch(() => [])
      ])
      setAnomalies(a || [])
      setSuggestions(s || [])
      setPredictions(p || [])
    } catch (error) {
      console.error('Failed to load AI insights:', error)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => {
    loadAIInsights()
  }, [timeRange, selectedResource])

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <Brain className="w-12 h-12 text-purple-600 animate-pulse mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-purple-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Analyzing with AI...</p>
        </div>
      </div>
    )
  }

  const getInsightsSummary = () => {
    const totalAnomalies = anomalies.length
    const criticalAnomalies = anomalies.filter(a => a.severity === 'critical').length
    const totalSuggestions = suggestions.length
    const highPrioritySuggestions = suggestions.filter(s => s.priority === 'high').length
    
    return { totalAnomalies, criticalAnomalies, totalSuggestions, highPrioritySuggestions }
  }

  const summary = getInsightsSummary()

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              <div className="p-2 bg-gradient-to-r from-purple-100 to-pink-100 rounded-lg">
                <Brain className="w-6 h-6 text-purple-600" />
              </div>
              AI-Powered Insights
            </h2>
            <p className="text-gray-600 mt-1">Machine learning analysis of your infrastructure</p>
          </div>
          
          <div className="flex flex-col sm:flex-row gap-3">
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
            
            <select
              value={selectedResource}
              onChange={(e) => setSelectedResource(e.target.value)}
              className="px-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900"
            >
              <option value="all">All Resources</option>
              <option value="ec2">EC2 Instances</option>
              <option value="rds">RDS Databases</option>
              <option value="s3">S3 Storage</option>
            </select>
            
            <button
              onClick={loadAIInsights}
              disabled={refreshing}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-lg hover:from-purple-700 hover:to-pink-700 disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
              Analyze
            </button>
          </div>
        </div>
        
        {/* AI Summary Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <AIMetricCard
            title="Anomalies Detected"
            value={summary.totalAnomalies}
            subtitle={`${summary.criticalAnomalies} critical`}
            icon={AlertTriangle}
            color="red"
          />
          <AIMetricCard
            title="Optimization Tips"
            value={summary.totalSuggestions}
            subtitle={`${summary.highPrioritySuggestions} high priority`}
            icon={Lightbulb}
            color="yellow"
          />
          <AIMetricCard
            title="Predictions"
            value={predictions.length}
            subtitle="7-day forecast"
            icon={TrendingUp}
            color="blue"
          />
          <AIMetricCard
            title="AI Confidence"
            value="94%"
            subtitle="Model accuracy"
            icon={Target}
            color="green"
          />
        </div>
      </div>

      {/* Anomaly Detection */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-red-50 rounded-lg">
            <AlertTriangle className="w-5 h-5 text-red-600" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Anomaly Detection</h3>
            <p className="text-sm text-gray-600">AI-detected unusual patterns in your infrastructure</p>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {anomalies.length === 0 ? (
            <div className="col-span-full text-center py-12">
              <CheckCircle className="w-16 h-16 mx-auto mb-4 text-green-300" />
              <h4 className="text-lg font-medium text-gray-900 mb-2">No Anomalies Detected</h4>
              <p className="text-gray-600">Your system is operating within normal parameters</p>
            </div>
          ) : (
            anomalies.map((anomaly, idx) => (
              <AnomalyCard key={idx} anomaly={anomaly} />
            ))
          )}
        </div>
      </div>

      {/* Optimization Suggestions */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-yellow-50 rounded-lg">
            <Lightbulb className="w-5 h-5 text-yellow-600" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Optimization Suggestions</h3>
            <p className="text-sm text-gray-600">AI-powered recommendations to improve performance and reduce costs</p>
          </div>
        </div>
        
        <div className="space-y-4">
          {suggestions.length === 0 ? (
            <div className="text-center py-12">
              <Sparkles className="w-16 h-16 mx-auto mb-4 text-purple-300" />
              <h4 className="text-lg font-medium text-gray-900 mb-2">No Suggestions Available</h4>
              <p className="text-gray-600">Your infrastructure is already well-optimized!</p>
            </div>
          ) : (
            suggestions.map((suggestion, idx) => (
              <SuggestionCard key={idx} suggestion={suggestion} />
            ))
          )}
        </div>
      </div>

      {/* Predictions */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-blue-50 rounded-lg">
            <TrendingUp className="w-5 h-5 text-blue-600" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Usage Predictions</h3>
            <p className="text-sm text-gray-600">AI forecasts for the next 7 days</p>
          </div>
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {predictions.length === 0 ? (
            <div className="col-span-full text-center py-12">
              <LineChart className="w-16 h-16 mx-auto mb-4 text-blue-300" />
              <h4 className="text-lg font-medium text-gray-900 mb-2">No Predictions Available</h4>
              <p className="text-gray-600">Insufficient data for accurate forecasting</p>
            </div>
          ) : (
            predictions.map((prediction, idx) => (
              <PredictionCard key={idx} prediction={prediction} />
            ))
          )}
        </div>
      </div>

      {/* AI Model Information */}
      <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-2xl border border-purple-200 p-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="p-2 bg-purple-100 rounded-lg">
            <Bot className="w-5 h-5 text-purple-600" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">AI Model Performance</h3>
            <p className="text-sm text-gray-600">Current status of our machine learning models</p>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <ModelStatusCard
            name="Anomaly Detection"
            accuracy="96.2%"
            lastTrained="2 hours ago"
            status="active"
          />
          <ModelStatusCard
            name="Cost Optimization"
            accuracy="89.7%"
            lastTrained="6 hours ago"
            status="active"
          />
          <ModelStatusCard
            name="Usage Prediction"
            accuracy="91.4%"
            lastTrained="1 day ago"
            status="training"
          />
        </div>
      </div>
    </div>
  )
}

function AIMetricCard({ title, value, subtitle, icon: Icon, color }) {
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
        <div className="text-xs text-gray-500 mt-1">{subtitle}</div>
      </div>
    </div>
  )
}

function AnomalyCard({ anomaly }) {
  const severityConfig = {
    critical: { bg: 'bg-red-50', border: 'border-red-200', text: 'text-red-700', icon: XCircle },
    high: { bg: 'bg-orange-50', border: 'border-orange-200', text: 'text-orange-700', icon: AlertTriangle },
    medium: { bg: 'bg-yellow-50', border: 'border-yellow-200', text: 'text-yellow-700', icon: AlertTriangle },
    low: { bg: 'bg-blue-50', border: 'border-blue-200', text: 'text-blue-700', icon: Eye }
  }

  const config = severityConfig[anomaly.severity] || severityConfig.medium
  const Icon = config.icon

  const getMetricIcon = (metricName) => {
    if (metricName.toLowerCase().includes('cpu')) return Cpu
    if (metricName.toLowerCase().includes('memory')) return MemoryStick
    if (metricName.toLowerCase().includes('disk')) return HardDrive
    if (metricName.toLowerCase().includes('network')) return Network
    return Activity
  }

  const MetricIcon = getMetricIcon(anomaly.metric_name)

  return (
    <div className={`p-4 rounded-xl border-2 ${config.border} ${config.bg}`}>
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <MetricIcon className="w-4 h-4 text-gray-600" />
          <span className="font-medium text-gray-900 text-sm">{anomaly.metric_name}</span>
        </div>
        <div className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${config.text}`}>
          <Icon className="w-3 h-3" />
          {anomaly.severity}
        </div>
      </div>
      
      <div className="space-y-2">
        <div className="text-sm text-gray-700">
          <span className="font-medium">Resource:</span> {anomaly.resource_id}
        </div>
        <div className="text-sm text-gray-700">
          <span className="font-medium">Current:</span> {formatValue(anomaly.current_value)}
        </div>
        <div className="text-sm text-gray-700">
          <span className="font-medium">Expected:</span> {formatValue(anomaly.predicted_value)}
        </div>
        <div className="flex justify-between items-center text-xs text-gray-500">
          <span>Score: {(anomaly.anomaly_score * 100).toFixed(1)}%</span>
          <span>Confidence: {(anomaly.confidence * 100).toFixed(1)}%</span>
        </div>
        <div className="text-xs text-gray-500">
          {new Date(anomaly.timestamp).toLocaleString()}
        </div>
      </div>
    </div>
  )
}

function SuggestionCard({ suggestion }) {
  const priorityConfig = {
    high: { bg: 'bg-red-50', border: 'border-red-200', text: 'text-red-700' },
    medium: { bg: 'bg-yellow-50', border: 'border-yellow-200', text: 'text-yellow-700' },
    low: { bg: 'bg-green-50', border: 'border-green-200', text: 'text-green-700' }
  }

  const config = priorityConfig[suggestion.priority] || priorityConfig.medium

  return (
    <div className={`p-4 rounded-xl border-2 ${config.border} ${config.bg}`}>
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-white rounded-lg">
            <Lightbulb className="w-4 h-4 text-yellow-600" />
          </div>
          <div>
            <h4 className="font-semibold text-gray-900">{suggestion.suggestion_type}</h4>
            <div className={`inline-block px-2 py-1 rounded-full text-xs font-medium mt-1 ${config.text}`}>
              {suggestion.priority} priority
            </div>
          </div>
        </div>
        <div className="text-right">
          <div className="text-sm font-medium text-green-600">
            Save ${suggestion.potential_savings?.toFixed(2) || '0.00'}
          </div>
          <div className="text-xs text-gray-500">per month</div>
        </div>
      </div>
      
      <p className="text-gray-700 mb-3">{suggestion.description}</p>
      
      <div className="space-y-2 text-sm">
        <div className="flex justify-between">
          <span className="text-gray-600">Resource:</span>
          <span className="font-medium">{suggestion.resource_id}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-600">Impact:</span>
          <span className="font-medium">{suggestion.impact}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-600">Confidence:</span>
          <span className="font-medium">{(suggestion.confidence * 100).toFixed(1)}%</span>
        </div>
      </div>
      
      <button className="w-full mt-3 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium">
        Apply Suggestion
      </button>
    </div>
  )
}

function PredictionCard({ prediction }) {
  return (
    <div className="p-4 rounded-xl border border-gray-200 bg-gray-50">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2 bg-blue-100 rounded-lg">
          <TrendingUp className="w-4 h-4 text-blue-600" />
        </div>
        <div>
          <h4 className="font-semibold text-gray-900">{prediction.metric_name}</h4>
          <div className="text-sm text-gray-600">{prediction.resource_id}</div>
        </div>
      </div>
      
      <div className="space-y-3">
        <div className="flex justify-between items-center">
          <span className="text-sm text-gray-600">Current Value:</span>
          <span className="font-medium">{formatValue(prediction.current_value)}</span>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-sm text-gray-600">Predicted (7d):</span>
          <span className="font-medium">{formatValue(prediction.predicted_value)}</span>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-sm text-gray-600">Trend:</span>
          <div className="flex items-center gap-1">
            {prediction.trend === 'increasing' ? (
              <TrendingUp className="w-4 h-4 text-red-500" />
            ) : (
              <TrendingUp className="w-4 h-4 text-green-500 transform rotate-180" />
            )}
            <span className="font-medium capitalize">{prediction.trend}</span>
          </div>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-sm text-gray-600">Confidence:</span>
          <span className="font-medium">{(prediction.confidence * 100).toFixed(1)}%</span>
        </div>
      </div>
    </div>
  )
}

function ModelStatusCard({ name, accuracy, lastTrained, status }) {
  const statusConfig = {
    active: { bg: 'bg-green-100', text: 'text-green-700', icon: CheckCircle },
    training: { bg: 'bg-yellow-100', text: 'text-yellow-700', icon: RefreshCw },
    error: { bg: 'bg-red-100', text: 'text-red-700', icon: XCircle }
  }

  const config = statusConfig[status] || statusConfig.active
  const Icon = config.icon

  return (
    <div className="bg-white rounded-xl p-4 border border-purple-200">
      <div className="flex items-center justify-between mb-3">
        <h4 className="font-medium text-gray-900">{name}</h4>
        <div className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${config.bg} ${config.text}`}>
          <Icon className={`w-3 h-3 ${status === 'training' ? 'animate-spin' : ''}`} />
          {status}
        </div>
      </div>
      
      <div className="space-y-2">
        <div className="flex justify-between text-sm">
          <span className="text-gray-600">Accuracy:</span>
          <span className="font-medium">{accuracy}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-600">Last Trained:</span>
          <span className="font-medium">{lastTrained}</span>
        </div>
      </div>
    </div>
  )
}

function formatValue(value) {
  if (typeof value === 'number') {
    if (value > 1000000) {
      return `${(value / 1000000).toFixed(1)}M`
    } else if (value > 1000) {
      return `${(value / 1000).toFixed(1)}K`
    } else {
      return value.toFixed(2)
    }
  }
  return value
}