import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

const client = axios.create({ baseURL: API_BASE, timeout: 15000 })

// Add request interceptor for debugging
client.interceptors.request.use(
  (config) => {
    console.log(`🔄 API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('❌ API Request Error:', error)
    return Promise.reject(error)
  }
)

// Add response interceptor for debugging
client.interceptors.response.use(
  (response) => {
    console.log(`✅ API Response: ${response.config.method?.toUpperCase()} ${response.config.url} - ${response.status}`)
    return response
  },
  (error) => {
    console.error(`❌ API Error: ${error.config?.method?.toUpperCase()} ${error.config?.url}`, error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// Enhanced cache for better performance
const cache = new Map()
const CACHE_DURATION = 60000 // 60 seconds for better performance
const QUICK_CACHE_DURATION = 10000 // 10 seconds for real-time data

const getCachedData = (key) => {
  const cached = cache.get(key)
  if (cached && Date.now() - cached.timestamp < CACHE_DURATION) {
    return cached.data
  }
  return null
}

const getQuickCachedData = (key) => {
  const cached = cache.get(key)
  if (cached && Date.now() - cached.timestamp < QUICK_CACHE_DURATION) {
    return cached.data
  }
  return null
}

const setCachedData = (key, data) => {
  cache.set(key, { data, timestamp: Date.now() })
}

// Clear cache function
const clearCache = () => {
  cache.clear()
}

// Preload critical data
const preloadCriticalData = async () => {
  try {
    await Promise.all([
      getDashboardMetrics(24),
      getEC2Instances(),
      getResourcesStatus()
    ])
  } catch (error) {
    console.warn('Preload failed:', error)
  }
}

const getHealth = async () => (await client.get('/health')).data
const getMonitoringHealth = async () => (await client.get('/api/v1/monitoring/health')).data

const getEC2Instances = async () => {
  const cacheKey = 'ec2_instances'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/v1/ec2/instances')).data
  setCachedData(cacheKey, data)
  return data
}

const getEC2Summary = async () => {
  const cacheKey = 'ec2_summary'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/v1/ec2/summary')).data
  setCachedData(cacheKey, data)
  return data
}

const getDashboardMetrics = async (hours = 24) => {
  const cacheKey = `dashboard_${hours}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/v1/monitoring/dashboard', { params: { hours } })).data
  setCachedData(cacheKey, data)
  return data
}

const getResourcesStatus = async () => {
  const cacheKey = 'resources_status'
  const cached = getQuickCachedData(cacheKey) // Use quick cache for real-time data
  if (cached) return cached
  
  const data = (await client.get('/api/v1/monitoring/resources/status')).data
  setCachedData(cacheKey, data)
  return data
}

// New detailed monitoring functions
const getDetailedInstanceMetrics = async (instanceId, hours = 24) => {
  const cacheKey = `instance_metrics_${instanceId}_${hours}`
  const cached = getQuickCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get(`/api/v1/ec2/instances/${instanceId}/metrics`, { 
    params: { hours } 
  })).data
  setCachedData(cacheKey, data)
  return data
}

const getInstanceStatus = async (instanceId) => {
  const cacheKey = `instance_status_${instanceId}`
  const cached = getQuickCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get(`/api/v1/ec2/instances/${instanceId}/status`)).data
  setCachedData(cacheKey, data)
  return data
}

const getAlerts = async (params = {}) => (await client.get('/api/v1/alerts', { params })).data
const acknowledgeAlert = async (alertId) => (await client.post(`/api/v1/alerts/${alertId}/acknowledge`)).data

const getCostSummary = async (days = 30) => {
  const cacheKey = `cost_summary_${days}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/v1/costs/summary', { params: { days } })).data
  setCachedData(cacheKey, data)
  return data
}

// ===== MULTI-CLOUD API FUNCTIONS =====

const getAvailableProviders = async () => {
  const cacheKey = 'available_providers'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/multi-cloud/providers')).data
  setCachedData(cacheKey, data)
  return data
}

const getMultiCloudDashboard = async () => {
  const cacheKey = 'multi_cloud_dashboard'
  const cached = getQuickCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/multi-cloud/dashboard')).data
  setCachedData(cacheKey, data)
  return data
}

const getAllComputeResources = async () => {
  const cacheKey = 'all_compute_resources'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/multi-cloud/compute-resources')).data
  setCachedData(cacheKey, data)
  return data
}

const getComputeResourcesSummary = async () => {
  const cacheKey = 'compute_summary'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/multi-cloud/compute-summary')).data
  setCachedData(cacheKey, data)
  return data
}

const getMultiCloudCostsSummary = async (days = 30) => {
  const cacheKey = `multi_cloud_costs_${days}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/multi-cloud/costs-summary', { params: { days } })).data
  setCachedData(cacheKey, data)
  return data
}

const getProviderComparison = async () => {
  const cacheKey = 'provider_comparison'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/multi-cloud/comparison')).data
  setCachedData(cacheKey, data)
  return data
}

const getResourceMetrics = async (provider, resourceId, hours = 1) => {
  const cacheKey = `resource_metrics_${provider}_${resourceId}_${hours}`
  const cached = getQuickCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get(`/api/multi-cloud/resource-metrics/${provider}/${resourceId}`, { 
    params: { hours } 
  })).data
  setCachedData(cacheKey, data)
  return data
}

const sendMultiCloudAlert = async (alertData) => {
  return (await client.post('/api/multi-cloud/alert', alertData)).data
}

// ===== AZURE API FUNCTIONS =====

const getAzureVMs = async () => {
  const cacheKey = 'azure_vms'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/v1/azure/vms')).data
  setCachedData(cacheKey, data)
  return data
}

const getAzureVMSummary = async () => {
  const cacheKey = 'azure_vm_summary'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/v1/azure/summary')).data
  setCachedData(cacheKey, data)
  return data
}

const startAzureVM = async (resourceGroup, vmName) => {
  return (await client.post(`/api/v1/azure/vms/${resourceGroup}/${vmName}/start`)).data
}

const stopAzureVM = async (resourceGroup, vmName) => {
  return (await client.post(`/api/v1/azure/vms/${resourceGroup}/${vmName}/stop`)).data
}

const restartAzureVM = async (resourceGroup, vmName) => {
  return (await client.post(`/api/v1/azure/vms/${resourceGroup}/${vmName}/restart`)).data
}

const getAzureVMMetrics = async (resourceGroup, vmName, hours = 1) => {
  const cacheKey = `azure_vm_metrics_${resourceGroup}_${vmName}_${hours}`
  const cached = getQuickCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get(`/api/azure/monitor/vm-overview/${resourceGroup}/${vmName}`, { 
    params: { hours } 
  })).data
  setCachedData(cacheKey, data)
  return data
}

// Azure Cost Management
const getAzureMonthlyCosts = async (months = 6) => {
  const cacheKey = `azure_monthly_costs_${months}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/azure/cost/monthly', { params: { months } })).data
  setCachedData(cacheKey, data)
  return data
}

const getAzureCostsByService = async (days = 30) => {
  const cacheKey = `azure_costs_by_service_${days}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/azure/cost/by-service', { params: { days } })).data
  setCachedData(cacheKey, data)
  return data
}

const getAzureBillingSummary = async () => {
  const cacheKey = 'azure_billing_summary'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/azure/cost/billing-summary')).data
  setCachedData(cacheKey, data)
  return data
}

const getAzureCostOptimizations = async () => {
  const cacheKey = 'azure_cost_optimizations'
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const data = (await client.get('/api/azure/cost/optimization-recommendations')).data
  setCachedData(cacheKey, data)
  return data
}

// Azure Monitor
const getAzureAlerts = async (resourceGroup = null) => {
  const cacheKey = `azure_alerts_${resourceGroup || 'all'}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const params = resourceGroup ? { resource_group: resourceGroup } : {}
  const data = (await client.get('/api/azure/monitor/alerts', { params })).data
  setCachedData(cacheKey, data)
  return data
}

const getAzureActivityLogs = async (resourceGroup = null, hours = 24) => {
  const cacheKey = `azure_activity_logs_${resourceGroup || 'all'}_${hours}`
  const cached = getQuickCachedData(cacheKey)
  if (cached) return cached
  
  const params = { hours }
  if (resourceGroup) params.resource_group = resourceGroup
  
  const data = (await client.get('/api/azure/monitor/activity-logs', { params })).data
  setCachedData(cacheKey, data)
  return data
}

const createAzureCPUAlert = async (resourceGroup, vmName, threshold = 80) => {
  return (await client.post('/api/azure/monitor/alerts/cpu', null, { 
    params: { resource_group: resourceGroup, vm_name: vmName, threshold } 
  })).data
}

const getChaosTests = async () => {
  try {
    return (await client.get('/api/v1/chaos/test-list')).data
  } catch (error) {
    console.warn('Failed to get chaos tests, returning empty array:', error)
    return []
  }
}
const createChaosTest = async (testData) => (await client.post('/api/v1/chaos/tests', testData)).data
const executeChaosTest = async (testId) => (await client.post(`/api/v1/chaos/tests/${testId}/execute`)).data
const getChaosResults = async () => (await client.get('/api/v1/chaos/results')).data
const simulateChaosFailure = async (resourceId, failureType) => (
  await client.post('/api/v1/chaos/tests/simulate/failure', {}, { 
    params: { resource_id: resourceId, failure_type: failureType } 
  })
).data
const getChaosHealth = async () => (await client.get('/api/v1/chaos/health')).data
const getChaosTestTypes = async () => {
  try {
    return (await client.get('/api/v1/chaos/test-types')).data
  } catch (error) {
    console.warn('Failed to get chaos test types, returning default:', error)
    return {
      test_types: {
        "cpu_spike": "Simulate high CPU usage",
        "memory_leak": "Simulate memory exhaustion", 
        "disk_fill": "Fill disk space",
        "network_delay": "Add network latency",
        "service_stop": "Stop critical services"
      },
      failure_types: ["cpu_spike", "memory_leak", "disk_fill", "network_delay", "service_stop"]
    }
  }
}
const toggleChaosMonkey = async (enabled) => (await client.post(`/api/v1/chaos/toggle-status?enabled=${enabled}`)).data

// Logs
const getRecentLogs = async (lines = 200, includeErrors = true) => (
  await client.get('/api/v1/logs/recent', { params: { lines, include_errors: includeErrors } })
).data
const searchLogs = async (q, maxHits = 200, errorsOnly = false) => (
  await client.get('/api/v1/logs/search', { params: { q, max_hits: maxHits, errors_only: errorsOnly } })
).data

// ML & AI Features
const detectAnomalies = async (hours = 24, resourceType = 'ec2', threshold = 0.1) => (
  await client.get('/api/v1/ml/anomalies/detect', { params: { hours, resource_type: resourceType, threshold } })
).data
const getOptimizationSuggestions = async (minSavings = 10, resourceType) => (
  await client.get('/api/v1/ml/optimization/suggestions', { params: { min_savings: minSavings, resource_type: resourceType } })
).data
const getUsagePredictions = async (resourceType = 'ec2', days = 7) => (
  await client.get('/api/v1/ml/predictions/cost', { params: { resource_type: resourceType, days } })
).data
const getAIRecommendations = async (limit = 10) => (
  await client.get('/api/v1/ai-insights/recommendations', { params: { limit } })
).data
const getMLModelStatus = async () => (
  await client.get('/api/v1/ml/models/status')
).data

// Optimization APIs
const getOptimizationStatus = async () => (
  await client.get('/status')
).data
const getOptimizationScore = async () => (
  await client.get('/score')
).data
const getOptimizationOpportunities = async (limit = 20) => (
  await client.get('/opportunities', { params: { limit } })
).data
const getOptimizationHistory = async (limit = 50) => (
  await client.get('/history', { params: { limit } })
).data
const runOptimizationCycle = async () => (
  await client.post('/run-cycle')
).data

// Real-time monitoring APIs
const getRealTimeMetrics = async (mode = 'enhanced') => (
  await client.get('/metrics/real-time', { params: { mode } })
).data.data
const getPerformancePredictions = async () => (
  await client.get('/predictions')
).data
const getIntelligentAlerts = async () => (
  await client.get('/alerts/intelligent')
).data

// ===== MULTI-CLOUD AI FEATURES =====
const getMultiCloudCostOptimization = async (providers = null, includeProjections = true, migrationAnalysis = false) => {
  const cacheKey = `multi_cloud_cost_opt_${JSON.stringify({providers, includeProjections, migrationAnalysis})}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const params = { include_projections: includeProjections, migration_analysis: migrationAnalysis }
  if (providers && providers.length > 0) params.providers = providers.join(',')
  
  const data = (await client.get('/api/v1/ml/multi-cloud/cost-optimization', { params })).data
  setCachedData(cacheKey, data)
  return data
}

const getMultiCloudHealthScore = async (providers = null, includeDetails = true) => {
  const cacheKey = `multi_cloud_health_${JSON.stringify({providers, includeDetails})}`
  const cached = getQuickCachedData(cacheKey) // Use quick cache for health data
  if (cached) return cached
  
  const params = { include_details: includeDetails }
  if (providers && providers.length > 0) params.providers = providers.join(',')
  
  const data = (await client.get('/api/v1/ml/multi-cloud/health-score', { params })).data
  setCachedData(cacheKey, data)
  return data
}

const getMultiCloudResourceRecommendations = async (providers = null, recommendationType = 'placement', minConfidence = 0.7, includeAnalysis = true) => {
  const cacheKey = `multi_cloud_recommendations_${JSON.stringify({providers, recommendationType, minConfidence, includeAnalysis})}`
  const cached = getCachedData(cacheKey)
  if (cached) return cached
  
  const params = { 
    recommendation_type: recommendationType, 
    min_confidence: minConfidence,
    include_analysis: includeAnalysis
  }
  if (providers && providers.length > 0) params.providers = providers.join(',')
  
  const data = (await client.get('/api/v1/ml/multi-cloud/resource-recommendations', { params })).data
  setCachedData(cacheKey, data)
  return data
}

export default {
  getHealth,
  getMonitoringHealth,
  getEC2Instances,
  getEC2Summary,
  getDashboardMetrics,
  getResourcesStatus,
  getDetailedInstanceMetrics,
  getInstanceStatus,
  getAlerts,
  acknowledgeAlert,
  getCostSummary,
  getChaosTests,
  createChaosTest,
  executeChaosTest,
  getChaosResults,
  simulateChaosFailure,
  getChaosHealth,
  getChaosTestTypes,
  toggleChaosMonkey,
  getRecentLogs,
  searchLogs,
  detectAnomalies,
  getOptimizationSuggestions,
  getUsagePredictions,
  getAIRecommendations,
  getMLModelStatus,
  getOptimizationStatus,
  getOptimizationScore,
  getOptimizationOpportunities,
  getOptimizationHistory,
  runOptimizationCycle,
  getRealTimeMetrics,
  getPerformancePredictions,
  getIntelligentAlerts,
  clearCache,
  preloadCriticalData,
  
  // Multi-Cloud Functions
  getAvailableProviders,
  getMultiCloudDashboard,
  getAllComputeResources,
  getComputeResourcesSummary,
  getMultiCloudCostsSummary,
  getProviderComparison,
  getResourceMetrics,
  sendMultiCloudAlert,
  
  // Azure VM Functions
  getAzureVMs,
  getAzureVMSummary,
  startAzureVM,
  stopAzureVM,
  restartAzureVM,
  getAzureVMMetrics,
  
  // Azure Cost Management
  getAzureMonthlyCosts,
  getAzureCostsByService,
  getAzureBillingSummary,
  getAzureCostOptimizations,
  
  // Azure Monitor
  getAzureAlerts,
  getAzureActivityLogs,
  createAzureCPUAlert,
  
  // Multi-cloud AI Features
  getMultiCloudCostOptimization,
  getMultiCloudHealthScore,
  getMultiCloudResourceRecommendations,
}

