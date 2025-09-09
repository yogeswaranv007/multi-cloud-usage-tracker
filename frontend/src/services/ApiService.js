import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

const client = axios.create({ baseURL: API_BASE, timeout: 15000 })

const getHealth = async () => (await client.get('/health')).data
const getMonitoringHealth = async () => (await client.get('/api/v1/monitoring/health')).data

const getEC2Instances = async () => (await client.get('/api/v1/ec2/instances')).data
const getEC2Summary = async () => (await client.get('/api/v1/ec2/summary')).data

const getDashboardMetrics = async (hours = 24) => (await client.get('/api/v1/monitoring/dashboard', { params: { hours } })).data
const getResourcesStatus = async () => (await client.get('/api/v1/monitoring/resources/status')).data

const getAlerts = async (params = {}) => (await client.get('/api/v1/alerts', { params })).data
const acknowledgeAlert = async (alertId) => (await client.post(`/api/v1/alerts/${alertId}/acknowledge`)).data

const getCostSummary = async (days = 30) => (await client.get('/api/v1/costs/summary', { params: { days } })).data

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
  getAlerts,
  acknowledgeAlert,
  getCostSummary,
  getChaosTests,
  getRecentLogs,
  searchLogs,
  detectAnomalies,
  getOptimizationSuggestions,
}

