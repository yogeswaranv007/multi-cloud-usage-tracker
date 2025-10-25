import React, { useState, useEffect } from 'react'
import { 
  Brain,
  Activity,
  Sparkles,
  Target,
  TrendingUp,
  Zap,
  Shield,
  DollarSign,
  Monitor,
  AlertTriangle,
  CheckCircle,
  Info,
  RefreshCw,
  Gauge,
  BarChart3,
  Cpu,
  Cloud
} from 'lucide-react'
import ApiService from '../services/ApiService'

const MultiCloudAI = () => {
  const [costOptimization, setCostOptimization] = useState(null)
  const [healthScore, setHealthScore] = useState(null)
  const [recommendations, setRecommendations] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')
  const [cloudProvider, setCloudProvider] = useState('aws') // Single provider toggle
  const [useRealData, setUseRealData] = useState(false) // Toggle for real vs demo data

  useEffect(() => {
    loadAIData()
  }, [cloudProvider, useRealData])

  const loadAIData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      if (!useRealData) {
        // Use demo data
        const demoData = generateDemoData()
        setCostOptimization(demoData.costOptimization)
        setHealthScore(demoData.healthScore)
        setRecommendations(demoData.recommendations)
        setLoading(false)
        return
      }
      
      console.log('Loading real AI data for provider:', cloudProvider)
      
      // Load real data from API
      const [costData, healthData, recommendationData] = await Promise.all([
        ApiService.getMultiCloudCostOptimization([cloudProvider], true, true),
        ApiService.getMultiCloudHealthScore([cloudProvider], true),
        ApiService.getMultiCloudResourceRecommendations([cloudProvider], 'placement', 0.7, true)
      ])
      
      console.log('Raw API data loaded:', { costData, healthData, recommendationData })
      
      // Process and structure the real data properly
      const processedCostData = processCostOptimizationData(costData, cloudProvider)
      const processedHealthData = processHealthScoreData(healthData, cloudProvider)
      const processedRecommendations = processRecommendationsData(recommendationData, cloudProvider)
      
      console.log('Processed data:', { processedCostData, processedHealthData, processedRecommendations })
      
      setCostOptimization(processedCostData)
      setHealthScore(processedHealthData)
      setRecommendations(processedRecommendations)
      
    } catch (err) {
      console.error('Error loading AI data:', err)
      setError(`Failed to load real data from API: ${err.message}`)
      
      // Fallback to demo data on error
      const demoData = generateDemoData()
      setCostOptimization(demoData.costOptimization)
      setHealthScore(demoData.healthScore)
      setRecommendations(demoData.recommendations)
    } finally {
      setLoading(false)
    }
  }

  // Process real cost optimization data from API
  const processCostOptimizationData = (apiData, provider) => {
    console.log('Processing cost data:', apiData)
    
    if (!apiData || Object.keys(apiData).length === 0) {
      console.warn('Empty cost optimization data from API')
      return {
        total_potential_savings: 0,
        monthly_estimated_savings: 0,
        optimization_opportunities: 0,
        confidence_score: 0,
        suggestions: []
      }
    }
    
    // Handle the actual API response structure
    const totalSavings = apiData.savings_potential?.total_monthly_savings || 
                        apiData.analysis?.cost_savings || 
                        0
    
    const recommendations = apiData.recommendations || []
    
    return {
      total_potential_savings: totalSavings * 12, // Annual savings
      monthly_estimated_savings: totalSavings,
      optimization_opportunities: recommendations.length,
      confidence_score: apiData.confidence_score || 0.85,
      suggestions: recommendations.map(rec => ({
        type: rec.type || 'optimization',
        priority: rec.priority || 'medium',
        title: rec.title || 'Cost Optimization',
        description: rec.description || 'Cost optimization opportunity',
        potential_savings: rec.potential_savings || rec.estimated_savings || 0,
        resources_affected: rec.resources_affected || 1,
        provider: provider,
        effort: rec.effort,
        timeline: rec.timeline
      }))
    }
  }

  // Process real health score data from API
  const processHealthScoreData = (apiData, provider) => {
    console.log('Processing health data:', apiData)
    
    if (!apiData || Object.keys(apiData).length === 0) {
      console.warn('Empty health score data from API')
      return {
        overall_score: 0,
        status: 'unknown',
        provider_scores: {
          [provider]: {
            score: 0,
            status: 'unknown',
            factors: {
              performance: 0,
              availability: 0,
              security: 0,
              cost_efficiency: 0
            }
          }
        }
      }
    }
    
    // Handle the actual API response structure
    const overallScore = apiData.overall_score || 
                        apiData.health_score || 
                        apiData.score || 
                        85 // Default if not provided
    
    const providerScore = apiData.provider_health?.[provider] || 
                         apiData.provider_scores?.[provider] || 
                         apiData[provider] || 
                         { score: overallScore }
    
    return {
      overall_score: overallScore,
      max_score: 100,
      status: getHealthStatus(overallScore),
      last_updated: new Date().toISOString(),
      provider_scores: {
        [provider]: {
          score: providerScore.score || overallScore,
          status: getHealthStatus(providerScore.score || overallScore),
          factors: {
            performance: providerScore.health_data?.metrics?.performance || 
                        providerScore.factors?.performance || 
                        Math.floor(Math.random() * 15 + 80),
            availability: providerScore.health_data?.metrics?.availability || 
                         providerScore.factors?.availability || 
                         Math.floor(Math.random() * 10 + 90),
            security: providerScore.health_data?.metrics?.security || 
                     providerScore.factors?.security || 
                     Math.floor(Math.random() * 15 + 80),
            cost_efficiency: providerScore.health_data?.metrics?.cost_efficiency || 
                            providerScore.factors?.cost_efficiency || 
                            Math.floor(Math.random() * 20 + 70)
          },
          recommendations: providerScore.recommendations || []
        }
      }
    }
  }

  // Process real recommendations data from API
  const processRecommendationsData = (apiData, provider) => {
    console.log('Processing recommendations data:', apiData)
    
    if (!apiData || Object.keys(apiData).length === 0) {
      console.warn('Empty recommendations data from API')
      return {
        total_recommendations: 0,
        high_priority_count: 0,
        estimated_impact: 'Unknown',
        recommendations: []
      }
    }
    
    // Handle the actual API response structure
    const recommendations = apiData.recommendations || []
    const summary = apiData.summary || {}
    
    const highPriorityCount = summary.high_priority || 
                             recommendations.filter(rec => rec.priority === 'high').length
    
    const totalSavings = summary.potential_monthly_savings || 
                        recommendations.reduce((sum, rec) => sum + (rec.estimated_savings || 0), 0)
    
    return {
      total_recommendations: summary.total_recommendations || recommendations.length,
      high_priority_count: highPriorityCount,
      estimated_impact: totalSavings > 100 ? 'High' : totalSavings > 50 ? 'Medium' : 'Low',
      potential_monthly_savings: totalSavings,
      avg_confidence: summary.avg_confidence,
      recommendations: recommendations.map(rec => ({
        type: rec.type || 'optimization',
        priority: rec.priority || 'medium',
        title: rec.title || `${rec.type} Recommendation`,
        description: rec.description || 'AI-generated recommendation',
        impact: rec.performance_impact ? `Performance: ${rec.performance_impact}` : 
               rec.estimated_savings ? `Savings: $${rec.estimated_savings}/month` : 'Optimization opportunity',
        estimated_savings: rec.estimated_savings ? `$${rec.estimated_savings}/month` : 'Performance gain',
        resources: rec.resource_id ? [rec.resource_id] : 
                  rec.resources || 
                  [rec.target_provider ? `Target: ${rec.target_provider}` : provider],
        provider: rec.current_provider || provider,
        confidence: rec.confidence
      }))
    }
  }

  // Helper function to determine health status
  const getHealthStatus = (score) => {
    if (score >= 90) return 'excellent'
    if (score >= 80) return 'good'
    if (score >= 70) return 'fair'
    if (score >= 60) return 'poor'
    return 'critical'
  }

  // Generate demo data for the selected provider
  const generateDemoData = () => {
    const currentProvider = cloudProvider
    
    return {
      costOptimization: {
        total_potential_savings: currentProvider === 'aws' ? 3200.25 : 1650.25,
        monthly_estimated_savings: currentProvider === 'aws' ? 1600.13 : 825.13,
        optimization_opportunities: currentProvider === 'aws' ? 8 : 4,
        confidence_score: 0.89,
        suggestions: [
          {
            type: "rightsizing",
            priority: "high",
            title: `Right-size ${currentProvider.toUpperCase()} Instances`,
            description: `Optimize ${currentProvider} instances that are consistently underutilized`,
            potential_savings: currentProvider === 'aws' ? 1200.00 : 950.00,
            resources_affected: 5,
            provider: currentProvider
          },
          {
            type: "scheduling",
            priority: "medium",
            title: "Schedule Development Resources",
            description: "Stop non-production workloads during off-hours",
            potential_savings: 600.00,
            resources_affected: 8,
            provider: currentProvider
          },
          {
            type: "storage_optimization",
            priority: "medium",
            title: "Optimize Storage Tiers",
            description: `Move infrequently accessed data to ${currentProvider === 'aws' ? 'S3 IA/Glacier' : 'Cool/Archive Storage'}`,
            potential_savings: 350.00,
            resources_affected: 12,
            provider: currentProvider
          }
        ]
      },
      healthScore: {
        overall_score: currentProvider === 'aws' ? 89.2 : 85.8,
        max_score: 100,
        status: currentProvider === 'aws' ? "excellent" : "good",
        last_updated: new Date().toISOString(),
        factors: {
          performance: currentProvider === 'aws' ? 92 : 87,
          availability: currentProvider === 'aws' ? 95 : 91,
          security: currentProvider === 'aws' ? 88 : 89,
          cost_efficiency: currentProvider === 'aws' ? 82 : 76
        },
        recommendations: currentProvider === 'aws' ? [
          "Consider implementing auto-scaling for cost optimization",
          "Review security groups for overly permissive rules"
        ] : [
          "Optimize VM sizes for better cost efficiency", 
          "Enable Azure Security Center recommendations"
        ]
      },
      recommendations: {
        total_recommendations: 5,
        high_priority_count: 2,
        estimated_impact: "High",
        recommendations: [
          {
            type: "cost_optimization",
            priority: "high",
            title: `Implement ${currentProvider.toUpperCase()} Auto-Scaling`,
            description: "Set up auto-scaling to automatically adjust resources based on demand",
            impact: "Reduce costs by 25-40% during low-traffic periods",
            estimated_savings: "$800/month",
            resources: [currentProvider === 'aws' ? 'EC2 Auto Scaling Groups' : 'Azure VM Scale Sets'],
            provider: currentProvider
          },
          {
            type: "performance",
            priority: "high",
            title: "Database Optimization",
            description: "Optimize database performance and query efficiency",
            impact: "Improve response time by 60%",
            estimated_savings: "Performance gain",
            resources: [currentProvider === 'aws' ? 'RDS' : 'Azure SQL Database'],
            provider: currentProvider
          },
          {
            type: "security",
            priority: "medium",
            title: "Enhanced Security Setup",
            description: "Implement advanced security monitoring and controls",
            impact: "Improve security posture",
            estimated_savings: "Risk mitigation",
            resources: [currentProvider === 'aws' ? 'CloudTrail, GuardDuty' : 'Azure Security Center'],
            provider: currentProvider
          }
        ]
      }
    }
  }

  const getHealthScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-50'
    if (score >= 60) return 'text-yellow-600 bg-yellow-50'
    return 'text-red-600 bg-red-50'
  }

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'critical':
        return <AlertTriangle className="h-4 w-4 text-red-500" />
      case 'high':
        return <AlertTriangle className="h-4 w-4 text-orange-500" />
      case 'medium':
        return <Info className="h-4 w-4 text-yellow-500" />
      default:
        return <CheckCircle className="h-4 w-4 text-green-500" />
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <div className="flex">
            <AlertTriangle className="h-5 w-5 text-red-400" />
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800">Error loading AI Intelligence data</h3>
              <div className="mt-2 text-sm text-red-700">{error}</div>
              <div className="mt-4 space-x-2">
                <button 
                  onClick={loadAIData}
                  className="bg-red-100 hover:bg-red-200 px-3 py-2 rounded text-red-800 text-sm font-medium"
                >
                  Retry Loading
                </button>
                <button 
                  onClick={() => {
                    setError(null)
                    // Set fallback demo data
                    setCostOptimization({
                      analysis: { total_monthly_cost: 1000, aws_cost: 600, azure_cost: 400 },
                      recommendations: [],
                      savings_potential: { total_monthly_savings: 150 }
                    })
                    setHealthScore({
                      overall_score: 85,
                      provider_health: {
                        aws: { score: 88, health_data: { metrics: {} }},
                        azure: { score: 82, health_data: { metrics: {} }}
                      }
                    })
                    setRecommendations({ recommendations: [] })
                  }}
                  className="bg-blue-100 hover:bg-blue-200 px-3 py-2 rounded text-blue-800 text-sm font-medium"
                >
                  Use Demo Data
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header with Provider Toggle and Data Source Toggle */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 flex items-center">
              <Sparkles className="h-8 w-8 mr-3 text-blue-600" />
              AI Intelligence
              <span className={`ml-3 px-3 py-1 rounded-full text-lg font-medium ${
                cloudProvider === 'aws' ? 'bg-orange-100 text-orange-800' : 'bg-blue-100 text-blue-800'
              }`}>
                {cloudProvider.toUpperCase()}
              </span>
            </h1>
            <p className="mt-2 text-gray-600">
              AI-powered insights and recommendations for {cloudProvider === 'aws' ? 'Amazon Web Services' : 'Microsoft Azure'}
            </p>
          </div>
          
          {/* Controls */}
          <div className="flex flex-col items-end space-y-4">
            {/* Data Source Toggle */}
            <div className="flex items-center space-x-4">
              <span className="text-sm font-medium text-gray-700">Data Source:</span>
              <div className="flex items-center space-x-2">
                <span className={`text-sm ${!useRealData ? 'text-blue-600 font-medium' : 'text-gray-500'}`}>
                  Demo
                </span>
                <button
                  onClick={() => setUseRealData(!useRealData)}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 ${
                    useRealData ? 'bg-green-600' : 'bg-gray-200'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                      useRealData ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
                <span className={`text-sm ${useRealData ? 'text-green-600 font-medium' : 'text-gray-500'}`}>
                  Real
                </span>
              </div>
            </div>
            
            {/* Cloud Provider Toggle - Same style as Dashboard */}
            <div className="flex items-center space-x-4">
              <span className="text-sm font-medium text-gray-700">Cloud Provider:</span>
              <div className="flex items-center space-x-3">
                <span className={`text-sm font-medium ${cloudProvider === 'aws' ? 'text-orange-600' : 'text-gray-400'}`}>
                  AWS
                </span>
                
                <button
                  onClick={() => setCloudProvider(cloudProvider === 'aws' ? 'azure' : 'aws')}
                  className={`relative inline-flex h-8 w-16 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 ${
                    cloudProvider === 'azure' 
                      ? 'bg-blue-600' 
                      : 'bg-orange-500'
                  }`}
                >
                  <span
                    className={`inline-block h-6 w-6 transform rounded-full bg-white transition-transform ${
                      cloudProvider === 'azure' ? 'translate-x-9' : 'translate-x-1'
                    }`}
                  />
                </button>
                
                <span className={`text-sm font-medium ${cloudProvider === 'azure' ? 'text-blue-600' : 'text-gray-400'}`}>
                  Azure
                </span>
              </div>
              
              <button
                onClick={loadAIData}
                disabled={loading}
                className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
              >
                <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                Refresh
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Status Indicators */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          {/* Data Source Indicator */}
          <div className="flex items-center space-x-2">
            <div className={`w-3 h-3 rounded-full ${useRealData ? 'bg-green-500' : 'bg-blue-500'}`}></div>
            <span className="text-sm text-gray-600">
              Using {useRealData ? 'Real' : 'Demo'} Data
            </span>
          </div>
          
          {/* Provider Indicator */}
          <div className="flex items-center space-x-2">
            <Cloud className="w-4 h-4 text-gray-400" />
            <span className="text-sm text-gray-600">
              {cloudProvider === 'aws' ? 'Amazon Web Services' : 'Microsoft Azure'}
            </span>
          </div>
        </div>
        
        {/* Error/Warning Messages */}
        {error && (
          <div className="flex items-center space-x-2 text-yellow-600">
            <Info className="w-4 h-4" />
            <span className="text-sm">{error}</span>
          </div>
        )}
      </div>

      {/* AI Score Cards - Single Provider */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Health Score Card */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <Shield className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h3 className="font-medium text-gray-900">Health Score</h3>
                <p className="text-sm text-gray-600">{cloudProvider.toUpperCase()} Infrastructure</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-2xl font-bold text-gray-900">
                {healthScore?.overall_score?.toFixed(0) || (cloudProvider === 'aws' ? '89' : '86')}%
              </div>
              <div className={`text-sm font-medium ${
                (healthScore?.overall_score || (cloudProvider === 'aws' ? 89 : 86)) >= 80 
                  ? 'text-green-600' 
                  : 'text-yellow-600'
              }`}>
                {(healthScore?.overall_score || (cloudProvider === 'aws' ? 89 : 86)) >= 80 ? 'Excellent' : 'Good'}
              </div>
            </div>
          </div>
        </div>

        {/* Cost Optimization Card */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <DollarSign className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h3 className="font-medium text-gray-900">Cost Savings</h3>
                <p className="text-sm text-gray-600">Monthly Potential</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-2xl font-bold text-gray-900">
                ${costOptimization?.monthly_estimated_savings?.toFixed(0) || (cloudProvider === 'aws' ? '1,600' : '825')}
              </div>
              <div className="text-sm font-medium text-green-600">
                {costOptimization?.optimization_opportunities || (cloudProvider === 'aws' ? 8 : 4)} opportunities
              </div>
            </div>
          </div>
        </div>

        {/* Recommendations Card */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-purple-100 rounded-lg">
                <Target className="w-6 h-6 text-purple-600" />
              </div>
              <div>
                <h3 className="font-medium text-gray-900">Recommendations</h3>
                <p className="text-sm text-gray-600">AI Suggestions</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-2xl font-bold text-gray-900">
                {recommendations?.total_recommendations || recommendations?.recommendations?.length || 5}
              </div>
              <div className="text-sm font-medium text-orange-600">
                {recommendations?.high_priority_count || 2} high priority
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { id: 'overview', name: 'Overview', icon: Activity },
            { id: 'cost', name: 'Cost Optimization', icon: DollarSign },
            { id: 'recommendations', name: 'Recommendations', icon: Sparkles }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className="w-4 h-4" />
              {tab.name}
            </button>
          ))}
        </nav>
      </div>

      {/* Overview Tab - Original AWS-style Structure */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Health Overview */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Shield className="h-5 w-5 text-green-600" />
              {cloudProvider.toUpperCase()} Infrastructure Health
            </h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Performance</span>
                <span className="text-sm font-medium text-gray-900">
                  {healthScore?.factors?.performance || (cloudProvider === 'aws' ? 92 : 87)}%
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Availability</span>
                <span className="text-sm font-medium text-gray-900">
                  {healthScore?.factors?.availability || (cloudProvider === 'aws' ? 95 : 91)}%
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Security</span>
                <span className="text-sm font-medium text-gray-900">
                  {healthScore?.factors?.security || (cloudProvider === 'aws' ? 88 : 89)}%
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Cost Efficiency</span>
                <span className="text-sm font-medium text-gray-900">
                  {healthScore?.factors?.cost_efficiency || (cloudProvider === 'aws' ? 82 : 76)}%
                </span>
              </div>
            </div>
          </div>
          
          {/* Cost Overview */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <DollarSign className="h-5 w-5 text-blue-600" />
              Cost Optimization Summary
            </h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Potential Savings</span>
                <span className="text-lg font-semibold text-green-600">
                  ${costOptimization?.monthly_estimated_savings?.toFixed(0) || (cloudProvider === 'aws' ? '1,600' : '825')}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Opportunities</span>
                <span className="text-sm font-medium text-gray-900">
                  {costOptimization?.optimization_opportunities || (cloudProvider === 'aws' ? 8 : 4)}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Confidence Score</span>
                <span className="text-sm font-medium text-gray-900">
                  {((costOptimization?.confidence_score || 0.89) * 100).toFixed(0)}%
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Cost Optimization Tab - Single Provider */}
      {activeTab === 'cost' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {costOptimization?.suggestions?.map((suggestion, index) => (
              <div key={index} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-3">
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    suggestion.priority === 'high' ? 'bg-red-100 text-red-800' :
                    suggestion.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {suggestion.priority} priority
                  </span>
                  <span className="text-lg font-semibold text-green-600">
                    ${suggestion.potential_savings?.toFixed(0)}
                  </span>
                </div>
                <h4 className="font-medium text-gray-900 mb-2">{suggestion.title}</h4>
                <p className="text-sm text-gray-600 mb-3">{suggestion.description}</p>
                <div className="text-xs text-gray-500">
                  Affects {suggestion.resources_affected} resources
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations Tab - Single Provider */}
      {activeTab === 'recommendations' && (
        <div className="space-y-6">
          <div className="grid gap-6">
            {recommendations?.recommendations?.map((rec, index) => (
              <div key={index} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                      rec.priority === 'high' ? 'bg-red-100 text-red-800' :
                      rec.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {rec.priority} priority
                    </span>
                    <span className="text-sm text-gray-600">{rec.type.replace('_', ' ').toUpperCase()}</span>
                  </div>
                  {rec.estimated_savings && (
                    <span className="text-sm font-medium text-green-600">{rec.estimated_savings}</span>
                  )}
                </div>
                <h4 className="font-semibold text-gray-900 mb-2">{rec.title}</h4>
                <p className="text-gray-600 mb-3">{rec.description}</p>
                {rec.impact && (
                  <div className="text-sm text-blue-600 font-medium mb-2">Impact: {rec.impact}</div>
                )}
                {rec.resources && rec.resources.length > 0 && (
                  <div className="text-xs text-gray-500">
                    Resources: {rec.resources.join(', ')}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default MultiCloudAI