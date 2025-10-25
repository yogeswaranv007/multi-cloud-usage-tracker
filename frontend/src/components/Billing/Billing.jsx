import React, { useEffect, useState } from 'react'
import { 
  DollarSign, 
  TrendingUp,
  TrendingDown, 
  CreditCard, 
  Calendar,
  PieChart,
  BarChart3,
  ArrowUpRight,
  ArrowDownRight,
  RefreshCw,
  Download,
  Filter,
  AlertTriangle,
  CheckCircle,
  Activity,
  Globe,
  Server,
  Database,
  Cloud
} from 'lucide-react'
import ApiService from '../../services/ApiService'

export default function Billing() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [timeRange, setTimeRange] = useState(30)
  const [cloudProvider, setCloudProvider] = useState('aws') // 'aws' or 'azure'

  const loadBillingData = async () => {
    try {
      setRefreshing(true)
      let data
      
      if (cloudProvider === 'aws') {
        data = await ApiService.getCostSummary(timeRange)
      } else if (cloudProvider === 'azure') {
        data = await ApiService.getAzureCostSummary(timeRange).catch(() => ({
          total_cost: 0,
          breakdown: [],
          period: timeRange,
          currency: 'USD'
        }))
      }
      
      setSummary(data)
    } catch (error) {
      console.error('Failed to load billing data:', error)
      setSummary(null)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => { 
    setLoading(true)
    loadBillingData()
  }, [timeRange, cloudProvider]) // Reload when provider or timeRange changes

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="relative">
            <RefreshCw className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading Billing Data...</p>
        </div>
      </div>
    )
  }

  if (!summary) {
    return (
      <div className="text-center py-12">
        <CreditCard className="w-16 h-16 mx-auto mb-4 text-gray-300" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Billing Data Available</h3>
        <p className="text-gray-600">Unable to load cost information at this time.</p>
      </div>
    )
  }

  const totalCost = summary.total_cost || 0
  const trendDirection = summary.cost_trend?.trend || 'stable'
  const changePercentage = summary.cost_trend?.change_percentage || 0

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-3">
              <div className="p-2 bg-green-50 rounded-lg">
                <DollarSign className="w-6 h-6 text-green-600" />
              </div>
              {cloudProvider === 'aws' ? 'AWS Cost Management' : 'Azure Cost Management'}
            </h2>
            <p className="text-gray-600 mt-1">Monitor and analyze your {cloudProvider.toUpperCase()} spending</p>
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
            <select
              value={timeRange}
              onChange={(e) => setTimeRange(Number(e.target.value))}
              className="px-4 py-2 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900"
            >
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
              <option value={365}>Last year</option>
            </select>
            
            <button
              onClick={loadBillingData}
              disabled={refreshing}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            
            <button className="flex items-center gap-2 px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors">
              <Download className="w-4 h-4" />
              Export
            </button>
          </div>
        </div>
      </div>

      {/* Cost Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <CostCard
          title="Total Cost"
          value={`$${totalCost.toFixed(2)}`}
          icon={DollarSign}
          color="blue"
          trend={trendDirection}
          trendValue={`${changePercentage >= 0 ? '+' : ''}${changePercentage.toFixed(1)}%`}
          subtitle={`Last ${timeRange} days`}
        />
        
        <CostCard
          title="Daily Average"
          value={`$${(totalCost / timeRange).toFixed(2)}`}
          icon={Calendar}
          color="green"
          trend={trendDirection === 'increasing' ? 'down' : 'up'}
          trendValue="Per day"
          subtitle="Average spending"
        />
        
        <CostCard
          title="Top Service"
          value={summary.top_service?.name || 'N/A'}
          icon={Server}
          color="purple"
          trend="neutral"
          trendValue={summary.top_service ? `$${summary.top_service.cost.toFixed(2)}` : '$0.00'}
          subtitle={summary.top_service ? `${summary.top_service.percentage}% of total` : 'No data'}
        />
        
        <CostCard
          title="Top Region"
          value={summary.top_region?.name || 'N/A'}
          icon={Globe}
          color="orange"
          trend="neutral"
          trendValue={summary.top_region ? `$${summary.top_region.cost.toFixed(2)}` : '$0.00'}
          subtitle={summary.top_region ? `${summary.top_region.percentage}% of total` : 'No data'}
        />
      </div>

      {/* Charts and Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Cost Trend Chart */}
        <ChartCard
          title="Cost Trend Analysis"
          icon={TrendingUp}
          description="Daily spending pattern over selected period"
        >
          <div className="space-y-4">
            <CostTrendChart data={summary.cost_trend?.daily || []} />
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-600">Trend Direction:</span>
              <div className="flex items-center gap-2">
                {trendDirection === 'increasing' ? (
                  <>
                    <ArrowUpRight className="w-4 h-4 text-red-500" />
                    <span className="text-red-600 font-medium">Increasing</span>
                  </>
                ) : trendDirection === 'decreasing' ? (
                  <>
                    <ArrowDownRight className="w-4 h-4 text-green-500" />
                    <span className="text-green-600 font-medium">Decreasing</span>
                  </>
                ) : (
                  <>
                    <Activity className="w-4 h-4 text-gray-500" />
                    <span className="text-gray-600 font-medium">Stable</span>
                  </>
                )}
              </div>
            </div>
          </div>
        </ChartCard>

        {/* Service Breakdown */}
        <ChartCard
          title="Service Cost Breakdown"
          icon={PieChart}
          description="Cost distribution across different services"
        >
          <div className="space-y-3">
            {summary.service_breakdown && summary.service_breakdown.length > 0 ? (
              summary.service_breakdown.slice(0, 5).map((service, index) => (
                <ServiceBreakdownItem 
                  key={service.name || index}
                  name={service.name}
                  cost={service.cost}
                  percentage={service.percentage}
                  color={getServiceColor(index)}
                />
              ))
            ) : (
              <div className="text-center py-8 text-gray-500">
                <Database className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                <p>No service breakdown available</p>
              </div>
            )}
          </div>
        </ChartCard>
      </div>

      {/* Cost Optimization Recommendations */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-yellow-50 rounded-lg">
            <AlertTriangle className="w-5 h-5 text-yellow-600" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Cost Optimization</h3>
            <p className="text-sm text-gray-600">Recommendations to reduce your cloud spending</p>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <RecommendationCard
            title="Unused Resources"
            description="Identify and terminate unused EC2 instances"
            potential="Save up to $150/month"
            icon={Server}
            priority="high"
          />
          <RecommendationCard
            title="Right-sizing"
            description="Optimize instance sizes based on usage patterns"
            potential="Save up to $80/month"
            icon={Activity}
            priority="medium"
          />
          <RecommendationCard
            title="Reserved Instances"
            description="Consider reserved instances for predictable workloads"
            potential="Save up to $200/month"
            icon={Calendar}
            priority="low"
          />
        </div>
      </div>

      {/* Detailed Cost Table */}
      <div className="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Detailed Cost Breakdown</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="text-left py-3 px-6 font-medium text-gray-900">Service</th>
                <th className="text-left py-3 px-6 font-medium text-gray-900">Region</th>
                <th className="text-right py-3 px-6 font-medium text-gray-900">Cost</th>
                <th className="text-right py-3 px-6 font-medium text-gray-900">% of Total</th>
                <th className="text-right py-3 px-6 font-medium text-gray-900">Trend</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {summary.detailed_breakdown && summary.detailed_breakdown.length > 0 ? (
                summary.detailed_breakdown.map((item, index) => (
                  <tr key={index} className="hover:bg-gray-50">
                    <td className="py-3 px-6">{item.service}</td>
                    <td className="py-3 px-6 text-gray-600">{item.region}</td>
                    <td className="py-3 px-6 text-right font-medium">${item.cost.toFixed(2)}</td>
                    <td className="py-3 px-6 text-right text-gray-600">{item.percentage.toFixed(1)}%</td>
                    <td className="py-3 px-6 text-right">
                      <TrendIndicator trend={item.trend} />
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="py-12 text-center text-gray-500">
                    No detailed breakdown available
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function CostCard({ title, value, icon: Icon, color, trend, trendValue, subtitle }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    red: 'bg-red-50 text-red-600',
    orange: 'bg-orange-50 text-orange-600',
    purple: 'bg-purple-50 text-purple-600'
  }

  return (
    <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-xl ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
        <div className="flex items-center gap-1 text-sm">
          {trend === 'up' ? (
            <ArrowUpRight className="w-4 h-4 text-green-500" />
          ) : trend === 'down' ? (
            <ArrowDownRight className="w-4 h-4 text-red-500" />
          ) : null}
        </div>
      </div>
      
      <div className="space-y-2">
        <h3 className="text-gray-600 text-sm font-medium">{title}</h3>
        <div className="text-2xl font-bold text-gray-900 truncate">{value}</div>
        <div className="text-xs text-gray-500">{subtitle}</div>
        <div className="text-sm font-medium text-gray-700">{trendValue}</div>
      </div>
    </div>
  )
}

function ChartCard({ title, icon: Icon, description, children }) {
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

function CostTrendChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="flex items-center justify-center h-32 text-gray-500">
        <div className="text-center">
          <BarChart3 className="w-8 h-8 mx-auto mb-2 text-gray-300" />
          <p className="text-sm">No trend data available</p>
        </div>
      </div>
    )
  }

  const max = Math.max(...data)
  const min = Math.min(...data)

  return (
    <div className="flex items-end justify-between gap-1 h-32 px-2">
      {data.slice(-14).map((value, index) => {
        const height = max > 0 ? Math.max(8, (value / max) * 120) : 8
        const isHighest = value === max
        const isLowest = value === min
        
        return (
          <div key={index} className="flex flex-col items-center gap-1">
            <div 
              className={`w-4 rounded-t transition-all hover:opacity-80 ${
                isHighest ? 'bg-red-400' : isLowest ? 'bg-green-400' : 'bg-blue-400'
              }`}
              style={{ height: `${height}px` }}
              title={`Day ${index + 1}: $${value.toFixed(2)}`}
            />
            <div className="text-xs text-gray-400 writing-mode-vertical">{index + 1}</div>
          </div>
        )
      })}
    </div>
  )
}

function ServiceBreakdownItem({ name, cost, percentage, color }) {
  return (
    <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
      <div className="flex items-center gap-3">
        <div className={`w-3 h-3 ${color} rounded-full`}></div>
        <span className="font-medium text-gray-900">{name}</span>
      </div>
      <div className="text-right">
        <div className="font-medium text-gray-900">${cost.toFixed(2)}</div>
        <div className="text-sm text-gray-600">{percentage.toFixed(1)}%</div>
      </div>
    </div>
  )
}

function RecommendationCard({ title, description, potential, icon: Icon, priority }) {
  const priorityColors = {
    high: 'border-red-200 bg-red-50',
    medium: 'border-yellow-200 bg-yellow-50',
    low: 'border-green-200 bg-green-50'
  }

  return (
    <div className={`p-4 rounded-lg border-2 ${priorityColors[priority]}`}>
      <div className="flex items-center gap-3 mb-3">
        <div className="p-2 bg-white rounded-lg">
          <Icon className="w-4 h-4 text-gray-600" />
        </div>
        <div className={`px-2 py-1 rounded text-xs font-medium ${
          priority === 'high' ? 'bg-red-100 text-red-700' :
          priority === 'medium' ? 'bg-yellow-100 text-yellow-700' :
          'bg-green-100 text-green-700'
        }`}>
          {priority.charAt(0).toUpperCase() + priority.slice(1)} Priority
        </div>
      </div>
      <h4 className="font-semibold text-gray-900 mb-2">{title}</h4>
      <p className="text-sm text-gray-600 mb-3">{description}</p>
      <div className="text-sm font-medium text-green-600">{potential}</div>
    </div>
  )
}

function TrendIndicator({ trend }) {
  if (trend === 'increasing') {
    return (
      <div className="flex items-center gap-1 text-red-600">
        <TrendingUp className="w-4 h-4" />
        <span className="text-xs">↑</span>
      </div>
    )
  } else if (trend === 'decreasing') {
    return (
      <div className="flex items-center gap-1 text-green-600">
        <TrendingDown className="w-4 h-4" />
        <span className="text-xs">↓</span>
      </div>
    )
  } else {
    return (
      <div className="flex items-center gap-1 text-gray-600">
        <Activity className="w-4 h-4" />
        <span className="text-xs">→</span>
      </div>
    )
  }
}

function getServiceColor(index) {
  const colors = [
    'bg-blue-500',
    'bg-green-500',
    'bg-purple-500',
    'bg-orange-500',
    'bg-red-500',
    'bg-yellow-500',
    'bg-indigo-500',
    'bg-pink-500'
  ]
  return colors[index % colors.length]
}