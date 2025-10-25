// frontend/src/components/Dashboard/MultiCloudDashboard.jsx
import React, { useState, useEffect } from 'react'
import { RefreshCw, Cloud, Server, DollarSign, AlertTriangle, TrendingUp } from 'lucide-react'
import ApiService from '../../services/ApiService'

const MultiCloudDashboard = () => {
  const [dashboardData, setDashboardData] = useState(null)
  const [providers, setProviders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedProvider, setSelectedProvider] = useState('all')
  const [refreshing, setRefreshing] = useState(false)

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const [dashboardResponse, providersResponse] = await Promise.all([
        ApiService.getMultiCloudDashboard(),
        ApiService.getAvailableProviders()
      ])
      
      setDashboardData(dashboardResponse)
      setProviders(providersResponse.available_providers || [])
    } catch (err) {
      setError(err.message || 'Failed to load dashboard data')
      console.error('Dashboard load error:', err)
    } finally {
      setLoading(false)
    }
  }

  const refreshDashboard = async () => {
    setRefreshing(true)
    await ApiService.clearCache()
    await loadDashboardData()
    setRefreshing(false)
  }

  const getProviderIcon = (provider) => {
    switch (provider?.toLowerCase()) {
      case 'aws':
        return '🟧'
      case 'azure':
        return '🔵'
      default:
        return '☁️'
    }
  }

  const getHealthStatusColor = (status) => {
    switch (status) {
      case 'healthy':
        return 'text-green-600 bg-green-100'
      case 'degraded':
        return 'text-yellow-600 bg-yellow-100'
      case 'unhealthy':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <RefreshCw className="h-8 w-8 animate-spin mx-auto mb-2 text-blue-500" />
          <p className="text-gray-600">Loading multi-cloud dashboard...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <div className="flex items-center">
          <AlertTriangle className="h-5 w-5 text-red-500 mr-2" />
          <p className="text-red-700">Error: {error}</p>
        </div>
        <button 
          onClick={loadDashboardData}
          className="mt-2 px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    )
  }

  const { summary, costs, health, providers_detail } = dashboardData || {}

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Multi-Cloud Dashboard</h1>
          <p className="text-gray-600">Monitor resources across AWS and Azure</p>
        </div>
        <div className="flex space-x-3">
          <select 
            value={selectedProvider}
            onChange={(e) => setSelectedProvider(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="all">All Providers</option>
            {providers.map(provider => (
              <option key={provider} value={provider}>
                {getProviderIcon(provider)} {provider.toUpperCase()}
              </option>
            ))}
          </select>
          <button
            onClick={refreshDashboard}
            disabled={refreshing}
            className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-3 bg-blue-100 rounded-lg">
              <Server className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Resources</p>
              <p className="text-2xl font-semibold text-gray-900">{summary?.total_resources || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-3 bg-green-100 rounded-lg">
              <DollarSign className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Cost</p>
              <p className="text-2xl font-semibold text-gray-900">
                ${summary?.total_cost?.toFixed(2) || '0.00'}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className="p-3 bg-purple-100 rounded-lg">
              <Cloud className="h-6 w-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active Providers</p>
              <p className="text-2xl font-semibold text-gray-900">{summary?.available_providers || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center">
            <div className={`p-3 rounded-lg ${getHealthStatusColor(summary?.overall_health)}`}>
              <TrendingUp className="h-6 w-6" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Overall Health</p>
              <p className="text-lg font-semibold capitalize">{summary?.overall_health || 'Unknown'}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Provider Status */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Cloud Provider Status</h2>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {Object.entries(providers_detail || {}).map(([provider, details]) => (
              <div key={provider} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center">
                    <span className="text-2xl mr-3">{getProviderIcon(provider)}</span>
                    <div>
                      <h3 className="font-semibold text-gray-900">{details.name}</h3>
                      <p className="text-sm text-gray-600">
                        {details.available ? 'Connected' : 'Disconnected'}
                      </p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    details.health?.status === 'healthy' ? 'bg-green-100 text-green-800' :
                    details.health?.status === 'degraded' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-red-100 text-red-800'
                  }`}>
                    {details.health?.status || 'Unknown'}
                  </span>
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Demo Mode:</span>
                    <span className={details.health?.demo_mode ? 'text-blue-600' : 'text-green-600'}>
                      {details.health?.demo_mode ? 'Yes' : 'No'}
                    </span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Services:</span>
                    <span className="text-gray-900">
                      {Object.keys(details.health?.services || {}).length} available
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Cost Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Cost by Provider</h2>
          </div>
          <div className="p-6">
            {costs?.providers && Object.keys(costs.providers).length > 0 ? (
              <div className="space-y-4">
                {Object.entries(costs.providers).map(([provider, data]) => (
                  <div key={provider} className="flex items-center justify-between">
                    <div className="flex items-center">
                      <span className="text-lg mr-2">{getProviderIcon(provider)}</span>
                      <span className="font-medium text-gray-900">{provider.toUpperCase()}</span>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-gray-900">
                        ${data.total?.toFixed(2) || '0.00'}
                      </p>
                      <p className="text-sm text-gray-600">
                        {data.percentage?.toFixed(1) || '0'}%
                      </p>
                    </div>
                  </div>
                ))}
                <div className="border-t pt-4 mt-4">
                  <div className="flex justify-between font-semibold">
                    <span>Total</span>
                    <span>${costs.total_cost?.toFixed(2) || '0.00'}</span>
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-gray-500 text-center py-4">No cost data available</p>
            )}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Cost Projections</h2>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              <div className="flex justify-between">
                <span className="text-gray-600">Daily Average:</span>
                <span className="font-medium">${costs?.daily_average?.toFixed(2) || '0.00'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Monthly Projection:</span>
                <span className="font-medium">${costs?.monthly_projection?.toFixed(2) || '0.00'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Period ({costs?.period_days || 0} days):</span>
                <span className="font-medium">${costs?.total_cost?.toFixed(2) || '0.00'}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default MultiCloudDashboard