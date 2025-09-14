import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

const client = axios.create({ baseURL: API_BASE, timeout: 15000 })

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

const getChaosTests = async () => (await client.get('/api/v1/chaos/tests')).data

// Logs
const getRecentLogs = async (lines = 200, includeErrors = true) => (
  await client.get('/api/v1/logs/recent', { params: { lines, include_errors: includeErrors } })
).data
const searchLogs = async (q, maxHits = 200, errorsOnly = false) => (
  await client.get('/api/v1/logs/search', { params: { q, max_hits: maxHits, errors_only: errorsOnly } })
).data

// ML
const detectAnomalies = async (hours = 24, resourceType = 'ec2', threshold = 0.1) => (
  await client.get('/api/v1/ml/anomalies/detect', { params: { hours, resource_type: resourceType, threshold } })
).data
const getOptimizationSuggestions = async (minSavings = 10, resourceType) => (
  await client.get('/api/v1/ml/optimization/suggestions', { params: { min_savings: minSavings, resource_type: resourceType } })
).data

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
  getRecentLogs,
  searchLogs,
  detectAnomalies,
  getOptimizationSuggestions,
  clearCache,
  preloadCriticalData,
}

