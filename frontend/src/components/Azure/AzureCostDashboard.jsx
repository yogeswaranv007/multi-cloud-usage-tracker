// frontend/src/components/Azure/AzureCostDashboard.jsx
import React, { useState, useEffect } from 'react'
import { DollarSign, TrendingUp, TrendingDown, PieChart, BarChart, AlertTriangle } from 'lucide-react'
import ApiService from '../../services/ApiService'

const AzureCostDashboard = () => {
  const [costData, setCostData] = useState({
    billing: null,
    monthly: [],
    services: [],
    optimizations: []
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedPeriod, setSelectedPeriod] = useState(30)

  useEffect(() => {
    loadCostData()
  }, [selectedPeriod])

  const loadCostData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const [billing, monthly, services, optimizations] = await Promise.all([
        ApiService.getAzureBillingSummary(),
        ApiService.getAzureMonthlyCosts(6),
        ApiService.getAzureCostsByService(selectedPeriod),
        ApiService.getAzureCostOptimizations()
      ])
      
      setCostData({
        billing,
        monthly,
        services,
        optimizations
      })
    } catch (err) {
      setError(err.message || 'Failed to load cost data')
      console.error('Cost data load error:', err)
    } finally {
      setLoading(false)
    }
  }

  const calculateTrend = (data) => {
    if (!data || data.length < 2) return { percentage: 0, direction: 'stable' }
    
    const current = data[data.length - 1]?.cost || 0
    const previous = data[data.length - 2]?.cost || 0
    
    if (previous === 0) return { percentage: 0, direction: 'stable' }
    
    const percentage = ((current - previous) / previous) * 100
    const direction = percentage > 0 ? 'up' : percentage < 0 ? 'down' : 'stable'
    
    return { percentage: Math.abs(percentage), direction }
  }

  const getTrendIcon = (direction) => {
    switch (direction) {
      case 'up':
        return <TrendingUp className="h-4 w-4 text-red-500" />
      case 'down':
        return <TrendingDown className="h-4 w-4 text-green-500" />
      default:
        return <div className="h-4 w-4 rounded-full bg-gray-400"></div>
    }
  }

  const getTrendColor = (direction) => {
    switch (direction) {
      case 'up':
        return 'text-red-600'
      case 'down':
        return 'text-green-600'
      default:
        return 'text-gray-600'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <DollarSign className="h-8 w-8 animate-pulse mx-auto mb-2 text-blue-500" />
          <p className="text-gray-600">Loading Azure cost data...</p>
        </div>
      </div>
    )
  }

  const trend = calculateTrend(costData.monthly)
  const totalOptimizationSavings = costData.optimizations.reduce((sum, opt) => sum + opt.potential_savings, 0)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Azure Cost Management</h1>
          <p className="text-gray-600">Monitor and optimize your Azure spending</p>
        </div>
        <div className="flex space-x-3">
          <select 
            value={selectedPeriod}
            onChange={(e) => setSelectedPeriod(parseInt(e.target.value))}
            className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
          >
            <option value={7}>Last 7 days</option>
            <option value={30}>Last 30 days</option>
            <option value={60}>Last 60 days</option>
            <option value={90}>Last 90 days</option>
          </select>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center">
            <AlertTriangle className="h-5 w-5 text-red-500 mr-2" />
            <p className="text-red-700">{error}</p>
          </div>
        </div>
      )}

      {/* Cost Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Current Month</p>
              <p className="text-2xl font-semibold text-gray-900">
                ${costData.billing?.total_cost?.toFixed(2) || '0.00'}
              </p>
            </div>
            <div className="p-3 bg-blue-100 rounded-lg">
              <DollarSign className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Monthly Trend</p>
              <div className="flex items-center space-x-2">
                <p className={`text-lg font-semibold ${getTrendColor(trend.direction)}`}>
                  {trend.percentage.toFixed(1)}%
                </p>
                {getTrendIcon(trend.direction)}
              </div>
            </div>
            <div className="p-3 bg-purple-100 rounded-lg">
              <TrendingUp className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Potential Savings</p>
              <p className="text-2xl font-semibold text-green-600">
                ${totalOptimizationSavings.toFixed(2)}
              </p>
            </div>
            <div className="p-3 bg-green-100 rounded-lg">
              <TrendingDown className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Services</p>
              <p className="text-2xl font-semibold text-gray-900">
                {costData.services.length}
              </p>
            </div>
            <div className="p-3 bg-indigo-100 rounded-lg">
              <BarChart className="h-6 w-6 text-indigo-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Monthly Cost Trend */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900 flex items-center">
            <TrendingUp className="h-5 w-5 mr-2" />
            Monthly Cost Trend
          </h2>
        </div>
        <div className="p-6">
          {costData.monthly.length > 0 ? (
            <div className="space-y-4">
              {costData.monthly.slice(-6).map((month, index) => (
                <div key={month.date} className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-900">{month.date}</span>
                  <div className="flex items-center space-x-3">
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full"
                        style={{
                          width: `${Math.min((month.cost / Math.max(...costData.monthly.map(m => m.cost))) * 100, 100)}%`
                        }}
                      ></div>
                    </div>
                    <span className="text-sm font-semibold text-gray-900 w-16 text-right">
                      ${month.cost.toFixed(2)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-4">No monthly cost data available</p>
          )}
        </div>
      </div>

      {/* Cost by Service */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center">
              <PieChart className="h-5 w-5 mr-2" />
              Cost by Service
            </h2>
          </div>
          <div className="p-6">
            {costData.services.length > 0 ? (
              <div className="space-y-4">
                {costData.services.slice(0, 6).map((service, index) => (
                  <div key={service.service} className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <div
                        className={`w-3 h-3 rounded-full bg-blue-${500 + (index * 100)}`}
                        style={{ backgroundColor: `hsl(${220 + index * 30}, 70%, 50%)` }}
                      ></div>
                      <div>
                        <p className="text-sm font-medium text-gray-900">
                          {service.service.replace('Microsoft.', '')}
                        </p>
                        <p className="text-xs text-gray-500">{service.description}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-semibold text-gray-900">
                        ${service.cost.toFixed(2)}
                      </p>
                      <p className="text-xs text-gray-500">{service.percentage}%</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-center py-4">No service cost data available</p>
            )}
          </div>
        </div>

        {/* Cost Optimization Recommendations */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center">
              <TrendingDown className="h-5 w-5 mr-2 text-green-500" />
              Optimization Opportunities
            </h2>
          </div>
          <div className="p-6">
            {costData.optimizations.length > 0 ? (
              <div className="space-y-4">
                {costData.optimizations.slice(0, 3).map((opt, index) => (
                  <div key={opt.resource_id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="text-sm font-medium text-gray-900">{opt.recommendation}</h4>
                        <p className="text-xs text-gray-600 mt-1">{opt.resource_type}</p>
                        <p className="text-xs text-gray-500 mt-1">{opt.description}</p>
                      </div>
                      <div className="text-right ml-4">
                        <p className="text-sm font-semibold text-green-600">
                          ${opt.potential_savings.toFixed(2)}/mo
                        </p>
                        <span className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${
                          opt.priority === 'High' ? 'bg-red-100 text-red-800' :
                          opt.priority === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-green-100 text-green-800'
                        }`}>
                          {opt.priority}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
                {costData.optimizations.length > 3 && (
                  <p className="text-sm text-gray-500 text-center">
                    +{costData.optimizations.length - 3} more recommendations
                  </p>
                )}
              </div>
            ) : (
              <div className="text-center py-4">
                <TrendingDown className="h-8 w-8 text-green-500 mx-auto mb-2" />
                <p className="text-gray-500">No optimization opportunities found</p>
                <p className="text-sm text-gray-400">Your Azure resources are well optimized!</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Billing Details */}
      {costData.billing && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Current Billing Period</h2>
            <p className="text-sm text-gray-600">{costData.billing.period}</p>
          </div>
          <div className="p-6">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {Object.entries(costData.billing.breakdown || {}).map(([service, cost]) => (
                <div key={service} className="text-center">
                  <p className="text-lg font-semibold text-gray-900">${cost.toFixed(2)}</p>
                  <p className="text-sm text-gray-600 capitalize">{service}</p>
                </div>
              ))}
            </div>
            <div className="mt-6 pt-6 border-t border-gray-200">
              <div className="flex justify-between items-center">
                <span className="text-lg font-medium text-gray-900">Total</span>
                <span className="text-2xl font-bold text-gray-900">
                  ${costData.billing.total_cost.toFixed(2)} {costData.billing.currency}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default AzureCostDashboard