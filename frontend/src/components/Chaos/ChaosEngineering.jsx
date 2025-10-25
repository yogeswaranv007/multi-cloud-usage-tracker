import React, { useState, useEffect } from 'react'
import { 
  Zap, 
  Play, 
  Shield, 
  Activity, 
  CheckCircle, 
  XCircle, 
  AlertTriangle, 
  BarChart,
  List,
  Settings,
  RefreshCw,
  Clock,
  Cpu,
  HardDrive,
  Network,
  Server,
  Target,
  TrendingUp,
  Plus,
  Info,
  AlertCircle,
  Loader
} from 'lucide-react'
import ApiService from '../../services/ApiService'

const ChaosEngineering = () => {
  const [cloudProvider, setCloudProvider] = useState('aws')
  const [tests, setTests] = useState([])
  const [results, setResults] = useState([])
  const [testTypes, setTestTypes] = useState([])
  const [instances, setInstances] = useState([])
  const [healthStatus, setHealthStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [chaosHealth, setChaosHealth] = useState(null)

  // Form states
  const [name, setName] = useState('')
  const [resourceId, setResourceId] = useState('')
  const [testType, setTestType] = useState('cpu_spike')
  const [probability, setProbability] = useState('50')
  const [isSubmitting, setIsSubmitting] = useState(false)

  // Quick test states
  const [quickTestResource, setQuickTestResource] = useState('')
  const [quickTestType, setQuickTestType] = useState('cpu_spike')
  const [isRunningQuickTest, setIsRunningQuickTest] = useState(false)

  // UI states
  const [activeTab, setActiveTab] = useState('dashboard')
  const [lastTestResult, setLastTestResult] = useState(null)
  const [showSuccessAnimation, setShowSuccessAnimation] = useState(false)

  const getTestTypeInfo = (type) => {
    const typeMap = {
      cpu_spike: { 
        icon: Cpu, 
        color: 'text-red-600', 
        bg: 'bg-red-50', 
        border: 'border-red-200' 
      },
      memory_stress: { 
        icon: HardDrive, 
        color: 'text-orange-600', 
        bg: 'bg-orange-50', 
        border: 'border-orange-200' 
      },
      network_delay: { 
        icon: Network, 
        color: 'text-blue-600', 
        bg: 'bg-blue-50', 
        border: 'border-blue-200' 
      },
      disk_stress: { 
        icon: Server, 
        color: 'text-purple-600', 
        bg: 'bg-purple-50', 
        border: 'border-purple-200' 
      }
    }
    return typeMap[type] || { 
      icon: Target, 
      color: 'text-gray-600', 
      bg: 'bg-gray-50', 
      border: 'border-gray-200' 
    }
  }

  const getHealthColor = (status) => {
    switch (status) {
      case 'healthy': return 'text-green-500'
      case 'warning': return 'text-yellow-500'
      case 'error': return 'text-red-500'
      default: return 'text-gray-500'
    }
  }

  const loadInstances = async () => {
    try {
      let instancesData = { instances: [] }
      if (cloudProvider === 'aws') {
        instancesData = await ApiService.getEC2Instances().catch(() => ({ instances: [] }))
      } else if (cloudProvider === 'azure') {
        const azureVMs = await ApiService.getAzureVMs().catch(() => [])
        instancesData = { 
          instances: azureVMs.map(vm => ({
            InstanceId: vm.id || vm.name,
            Tags: [{ Key: 'Name', Value: vm.name }],
            InstanceType: vm.size,
            State: { Name: vm.power_state }
          }))
        }
      }
      setInstances(instancesData.instances || [])
    } catch (err) {
      console.error('Error loading instances:', err)
      setInstances([])
    }
  }

  const loadData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      // Load all data in parallel
      const [tests, allResults, types, health] = await Promise.all([
        ApiService.getChaosTests().catch(() => []),
        ApiService.getChaosResults().catch(() => []),
        ApiService.getChaosTestTypes().catch(() => []),
        ApiService.getChaosHealth().catch(() => ({ status: 'unknown' }))
      ])
      
      // Load instances based on selected provider
      await loadInstances()
      
      // Get cached results from localStorage and merge
      const cachedResults = JSON.parse(localStorage.getItem('chaosTestResults') || '[]')
      
      // Remove duplicates based on test_id
      const uniqueResults = allResults.filter((result, index, self) => 
        index === self.findIndex(r => r.test_id === result.test_id)
      )
      
      // Sort by execution time (newest first)
      uniqueResults.sort((a, b) => new Date(b.execution_time) - new Date(a.execution_time))
      
      setTests(tests)
      setResults(uniqueResults)
      setTestTypes(types)
      setHealthStatus(health.status)
      setChaosHealth(health)
    } catch (err) {
      console.error('Error loading chaos data:', err)
      setError(`Failed to load chaos engineering data: ${err.message || err}`)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { 
    loadData()
    const interval = setInterval(loadData, 30000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    loadInstances()
  }, [cloudProvider])

  const createTest = async (e) => {
    e.preventDefault()
    if (!name.trim() || !resourceId.trim()) {
      setError('Name and Resource ID are required')
      return
    }
    
    try {
      setIsSubmitting(true)
      setError(null)
      
      const testData = {
        test_id: `test_${Date.now()}`,
        name: name.trim(),
        description: `UI Created: ${testType} test for ${resourceId}`,
        resource_type: 'ec2',
        resource_id: resourceId.trim(),
        test_type: testType,
        probability: Number(probability),
        enabled: true,
        is_active: true
      }
      
      await ApiService.createChaosTest(testData)
      await loadData()
      
      // Clear form
      setName('')
      setResourceId('')
      setTestType('cpu_spike')
      setProbability('50')
      
    } catch (err) {
      setError('Failed to create test: ' + (err.response?.data?.detail || err.message))
    } finally {
      setIsSubmitting(false)
    }
  }

  const executeTest = async (testId) => {
    try {
      setError(null)
      await ApiService.executeChaosTest(testId)
      await loadData()
    } catch (err) {
      setError('Failed to execute test: ' + (err.response?.data?.detail || err.message))
    }
  }

  const runQuickTest = async () => {
    if (!quickTestResource.trim()) {
      setError('Resource ID is required for quick test')
      return
    }
    
    try {
      setIsRunningQuickTest(true)
      setError(null)
      setLastTestResult(null)
      
      const result = await ApiService.simulateChaosFailure(quickTestResource.trim(), quickTestType)
      
      // Add to results immediately
      const updatedResults = [result, ...results.slice(0, 9)]
      setResults(updatedResults)
      
      // Save to localStorage for persistence
      const cachedResults = JSON.parse(localStorage.getItem('chaosTestResults') || '[]')
      const newCachedResults = [result, ...cachedResults.slice(0, 9)]
      localStorage.setItem('chaosTestResults', JSON.stringify(newCachedResults))
      
      // Set success state and trigger animation
      setLastTestResult(result)
      setShowSuccessAnimation(true)
      setTimeout(() => setShowSuccessAnimation(false), 3000)
      
      // Clear form
      setQuickTestResource('')
      
    } catch (err) {
      setError('Failed to run quick test: ' + (err.response?.data?.detail || err.message))
    } finally {
      setIsRunningQuickTest(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 flex items-center justify-center">
        <div className="text-center">
          <div className="relative">
            <Loader className="w-12 h-12 text-blue-600 animate-spin mx-auto" />
            <div className="absolute inset-0 w-12 h-12 border-4 border-blue-200 border-t-transparent rounded-full animate-spin mx-auto"></div>
          </div>
          <p className="text-gray-600 mt-4 text-lg">Loading Chaos Engineering...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        
        {/* Header Section */}
        <div className="bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden">
          <div className="bg-gradient-to-r from-red-500 to-orange-500 p-6 text-white">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="bg-white/20 p-3 rounded-xl">
                  <Zap className="w-8 h-8" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold">Chaos Engineering</h1>
                  <p className="text-red-100 mt-1">Test system resilience and identify weaknesses</p>
                </div>
              </div>
              
              {/* Cloud Provider Toggle */}
              <div className="flex items-center space-x-6">
                <div className="flex items-center space-x-3">
                  <span className="text-white text-sm font-medium">Cloud Provider:</span>
                  <div className="flex space-x-1 bg-white/20 rounded-lg p-1">
                    {['aws', 'azure'].map((provider) => (
                      <button
                        key={provider}
                        onClick={() => setCloudProvider(provider)}
                        className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
                          cloudProvider === provider
                            ? 'bg-white text-red-600 shadow-sm'
                            : 'text-white hover:bg-white/20'
                        }`}
                      >
                        {provider.toUpperCase()}
                      </button>
                    ))}
                  </div>
                </div>
                
                <div className="text-right">
                  <div className={`flex items-center gap-2 text-lg font-semibold`}>
                    <Shield className={`w-5 h-5 ${getHealthColor(healthStatus)}`} />
                    <span className="text-white">
                      System {healthStatus || 'Unknown'}
                    </span>
                  </div>
                  <p className="text-red-100 text-sm mt-1">
                    {results.length} tests executed
                  </p>
                </div>
              </div>
            </div>
          </div>
          
          {/* Tab Navigation */}
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6">
              {[
                { id: 'dashboard', label: 'Dashboard', icon: Activity },
                { id: 'quicktest', label: 'Quick Test', icon: Zap },
                { id: 'results', label: 'Test Results', icon: TrendingUp },
                { id: 'create', label: 'Create Test', icon: Plus }
              ].map(tab => {
                const Icon = tab.icon
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center gap-2 py-4 px-2 border-b-2 font-medium text-sm transition-colors ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    {tab.label}
                  </button>
                )
              })}
            </nav>
          </div>
        </div>

        {/* Error/Success Notifications */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 flex items-center gap-3 animate-pulse">
            <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0" />
            <p className="text-red-700">{error}</p>
            <button 
              onClick={() => setError(null)}
              className="ml-auto text-red-500 hover:text-red-700"
            >
              ×
            </button>
          </div>
        )}

        {showSuccessAnimation && lastTestResult && (
          <div className="bg-green-50 border border-green-200 rounded-xl p-4 flex items-center gap-3 animate-bounce">
            <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
            <div>
              <p className="text-green-700 font-semibold">Chaos Test Completed Successfully!</p>
              <p className="text-green-600 text-sm">Test ID: {lastTestResult.test_id}</p>
            </div>
          </div>
        )}

        {/* Dashboard Tab */}
        {activeTab === 'dashboard' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Stats Cards */}
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm font-medium">Total Tests</p>
                  <p className="text-3xl font-bold text-gray-900">{results.length}</p>
                </div>
                <div className="bg-blue-50 p-3 rounded-xl">
                  <Target className="w-6 h-6 text-blue-600" />
                </div>
              </div>
            </div>

            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm font-medium">Success Rate</p>
                  <p className="text-3xl font-bold text-green-600">
                    {results.length > 0 ? Math.round((results.filter(r => r.success).length / results.length) * 100) : 0}%
                  </p>
                </div>
                <div className="bg-green-50 p-3 rounded-xl">
                  <CheckCircle className="w-6 h-6 text-green-600" />
                </div>
              </div>
            </div>

            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm font-medium">Active Tests</p>
                  <p className="text-3xl font-bold text-orange-600">{tests.filter(t => t.enabled).length}</p>
                </div>
                <div className="bg-orange-50 p-3 rounded-xl">
                  <Activity className="w-6 h-6 text-orange-600" />
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm font-medium">Cloud Provider</p>
                  <p className="text-2xl font-bold text-purple-600">{cloudProvider.toUpperCase()}</p>
                  <p className="text-sm text-gray-500">{instances.length} resources</p>
                </div>
                <div className="bg-purple-50 p-3 rounded-xl">
                  <Server className="w-6 h-6 text-purple-600" />
                </div>
              </div>
            </div>

            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-500 text-sm font-medium">Last Test</p>
                  <p className="text-sm font-medium text-gray-900">
                    {results.length > 0 ? new Date(results[0].execution_time).toLocaleDateString() : 'Never'}
                  </p>
                </div>
                <div className="bg-purple-50 p-3 rounded-xl">
                  <Clock className="w-6 h-6 text-purple-600" />
                </div>
              </div>
            </div>

            {/* Recent Activity */}
            <div className="col-span-full bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Activity className="w-5 h-5" />
                Recent Activity
              </h3>
              <div className="space-y-3">
                {results.slice(0, 3).map((result, index) => {
                  const typeInfo = getTestTypeInfo(result.details?.action?.includes('cpu') ? 'cpu_spike' : 'network_delay')
                  const Icon = typeInfo.icon
                  return (
                    <div key={result.test_id} className="flex items-center gap-3 p-3 bg-gray-50 rounded-xl">
                      <div className={`p-2 rounded-lg ${typeInfo.bg} ${typeInfo.border} border`}>
                        <Icon className={`w-4 h-4 ${typeInfo.color}`} />
                      </div>
                      <div className="flex-1">
                        <p className="font-medium text-gray-900">{result.test_id}</p>
                        <p className="text-sm text-gray-500">{result.details?.action || 'Unknown action'}</p>
                      </div>
                      <div className="text-right">
                        <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${
                          result.success ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                        }`}>
                          {result.success ? <CheckCircle className="w-3 h-3" /> : <XCircle className="w-3 h-3" />}
                          {result.success ? 'Success' : 'Failed'}
                        </div>
                        <p className="text-xs text-gray-500 mt-1">
                          {new Date(result.execution_time).toLocaleTimeString()}
                        </p>
                      </div>
                    </div>
                  )
                })}
                {results.length === 0 && (
                  <div className="text-center py-8 text-gray-500">
                    <Target className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                    <p>No chaos tests executed yet</p>
                    <p className="text-sm">Run your first test to see activity here</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Quick Test Tab */}
        {activeTab === 'quicktest' && (
          <div className="bg-white rounded-2xl shadow-lg border border-gray-100 overflow-hidden">
            <div className="bg-gradient-to-r from-blue-500 to-purple-500 p-6 text-white">
              <div className="flex items-center gap-3">
                <div className="bg-white/20 p-2 rounded-lg">
                  <Zap className="w-6 h-6" />
                </div>
                <div>
                  <h2 className="text-xl font-bold">Quick Chaos Test</h2>
                  <p className="text-blue-100">Run instant chaos tests on your EC2 instances</p>
                </div>
              </div>
            </div>
            
            <div className="p-6 space-y-6">
              {/* Available Instances */}
              {instances.length > 0 && (
                <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                  <h3 className="text-sm font-semibold text-blue-900 mb-3 flex items-center gap-2">
                    <Server className="w-4 h-4" />
                    Available EC2 Instances
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                    {instances.map((instance) => (
                      <button
                        key={instance.instance_id}
                        onClick={() => setQuickTestResource(instance.instance_id)}
                        className={`text-left p-3 rounded-lg border transition-all ${
                          quickTestResource === instance.instance_id
                            ? 'bg-blue-100 border-blue-300 text-blue-900'
                            : 'bg-white border-gray-200 hover:border-blue-300 hover:bg-blue-50'
                        }`}
                      >
                        <div className="font-medium text-sm">{instance.instance_id}</div>
                        <div className="text-xs text-gray-600 mt-1">
                          {instance.tags?.Name || 'No name'} • {instance.state}
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Test Configuration */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Target Resource ID
                    </label>
                    <input
                      type="text"
                      value={quickTestResource}
                      onChange={(e) => setQuickTestResource(e.target.value)}
                      placeholder="Enter EC2 instance ID (e.g., i-1234567890abcdef0)"
                      className="w-full px-4 py-3 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Chaos Test Type
                    </label>
                    <div className="grid grid-cols-1 gap-3">
                      {[
                        { id: 'cpu_spike', label: 'CPU Spike', desc: 'Simulate high CPU usage' },
                        { id: 'memory_stress', label: 'Memory Stress', desc: 'Test memory exhaustion' },
                        { id: 'network_delay', label: 'Network Delay', desc: 'Add network latency' },
                        { id: 'disk_stress', label: 'Disk Stress', desc: 'Test disk I/O overload' }
                      ].map(type => {
                        const typeInfo = getTestTypeInfo(type.id)
                        const Icon = typeInfo.icon
                        return (
                          <button
                            key={type.id}
                            onClick={() => setQuickTestType(type.id)}
                            className={`flex items-center gap-3 p-3 border rounded-lg transition-all ${
                              quickTestType === type.id
                                ? `${typeInfo.bg} ${typeInfo.border} border-2`
                                : 'border-gray-200 hover:border-gray-300'
                            }`}
                          >
                            <div className={`p-2 rounded-lg ${typeInfo.bg} border ${typeInfo.border}`}>
                              <Icon className={`w-4 h-4 ${typeInfo.color}`} />
                            </div>
                            <div className="text-left">
                              <div className="font-medium text-gray-900">{type.label}</div>
                              <div className="text-sm text-gray-500">{type.desc}</div>
                            </div>
                          </button>
                        )
                      })}
                    </div>
                  </div>
                </div>

                <div className="bg-gray-50 rounded-xl p-6">
                  <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <Info className="w-5 h-5 text-blue-600" />
                    Test Preview
                  </h3>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center py-2 border-b border-gray-200">
                      <span className="text-sm text-gray-600">Target:</span>
                      <span className="font-medium text-gray-900">
                        {quickTestResource || 'Not selected'}
                      </span>
                    </div>
                    <div className="flex justify-between items-center py-2 border-b border-gray-200">
                      <span className="text-sm text-gray-600">Test Type:</span>
                      <span className="font-medium text-gray-900">
                        {quickTestType.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      </span>
                    </div>
                    <div className="flex justify-between items-center py-2">
                      <span className="text-sm text-gray-600">Duration:</span>
                      <span className="font-medium text-gray-900">~30 seconds</span>
                    </div>
                    
                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mt-4">
                      <div className="flex items-center gap-2 text-yellow-800">
                        <AlertCircle className="w-4 h-4" />
                        <span className="text-sm font-medium">Safety Mode Active</span>
                      </div>
                      <p className="text-xs text-yellow-700 mt-1">
                        Tests run in simulation mode. No actual system changes are made.
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Execute Button */}
              <div className="flex justify-center pt-4">
                <button
                  onClick={runQuickTest}
                  disabled={!quickTestResource.trim() || isRunningQuickTest}
                  className="flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-red-500 to-orange-500 text-white rounded-xl font-semibold disabled:opacity-50 disabled:cursor-not-allowed hover:from-red-600 hover:to-orange-600 transition-all transform hover:scale-105 shadow-lg"
                >
                  {isRunningQuickTest ? (
                    <>
                      <Loader className="w-5 h-5 animate-spin" />
                      Running Chaos Test...
                    </>
                  ) : (
                    <>
                      <Zap className="w-5 h-5" />
                      Execute Chaos Test
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Test Results Tab */}
        {activeTab === 'results' && (
          <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
              <TrendingUp className="w-6 h-6 text-green-600" />
              Test Results
            </h2>
            <div className="space-y-4">
              {results.map((result, index) => (
                <div key={result.test_id} className="border border-gray-200 rounded-xl p-4 hover:shadow-md transition-shadow">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-lg ${result.success ? 'bg-green-100 border-green-200' : 'bg-red-100 border-red-200'} border`}>
                        {result.success ? (
                          <CheckCircle className="w-4 h-4 text-green-600" />
                        ) : (
                          <XCircle className="w-4 h-4 text-red-600" />
                        )}
                      </div>
                      <div>
                        <h3 className="font-semibold text-gray-900">{result.test_id}</h3>
                        <p className="text-sm text-gray-600">{result.details?.action || 'Unknown action'}</p>
                      </div>
                    </div>
                    <div className={`px-3 py-1 rounded-full text-sm font-medium ${
                      result.success ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                    }`}>
                      {result.success ? 'Success' : 'Failed'}
                    </div>
                  </div>
                  <div className="text-sm text-gray-600">
                    Executed: {new Date(result.execution_time).toLocaleString()}
                    {result.recovery_time && (
                      <span className="ml-4">Recovery: {result.recovery_time}s</span>
                    )}
                  </div>
                  {result.impact_assessment && (
                    <div className="text-xs text-gray-500 mt-2">
                      Impact: {result.impact_assessment}
                    </div>
                  )}
                  {result.details && Object.keys(result.details).length > 0 && (
                    <div className="text-xs text-gray-500 mt-1">
                      Details: {JSON.stringify(result.details, null, 2)}
                    </div>
                  )}
                </div>
              ))}
              {results.length === 0 && (
                <div className="text-center py-12 text-gray-500">
                  <TrendingUp className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <h3 className="text-lg font-medium mb-2">No Test Results Yet</h3>
                  <p>Run a chaos test to see results here</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Create Test Tab */}
        {activeTab === 'create' && (
          <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-6 flex items-center gap-2">
              <Plus className="w-6 h-6 text-blue-600" />
              Create Custom Test
            </h2>
            <form onSubmit={createTest} className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Test Name
                    </label>
                    <input
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      placeholder="Enter test name"
                      className="w-full px-4 py-3 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Resource ID
                    </label>
                    <input
                      type="text"
                      value={resourceId}
                      onChange={(e) => setResourceId(e.target.value)}
                      placeholder="Enter EC2 instance ID"
                      className="w-full px-4 py-3 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900 placeholder-gray-500"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Test Type
                    </label>
                    <select
                      value={testType}
                      onChange={(e) => setTestType(e.target.value)}
                      className="w-full px-4 py-3 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-400 focus:border-blue-400 bg-blue-50 text-gray-900"
                    >
                      <option value="cpu_spike">CPU Spike</option>
                      <option value="memory_stress">Memory Stress</option>
                      <option value="network_delay">Network Delay</option>
                      <option value="disk_stress">Disk Stress</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Probability ({probability}%)
                    </label>
                    <input
                      type="range"
                      min="10"
                      max="100"
                      step="10"
                      value={probability}
                      onChange={(e) => setProbability(e.target.value)}
                      className="w-full"
                    />
                    <div className="flex justify-between text-xs text-gray-500 mt-1">
                      <span>10%</span>
                      <span>50%</span>
                      <span>100%</span>
                    </div>
                  </div>
                </div>

                <div className="bg-gray-50 rounded-xl p-6">
                  <h3 className="font-semibold text-gray-900 mb-4">Test Summary</h3>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Name:</span>
                      <span className="font-medium">{name || 'Not set'}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Target:</span>
                      <span className="font-medium">{resourceId || 'Not set'}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Type:</span>
                      <span className="font-medium">{testType.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">Probability:</span>
                      <span className="font-medium">{probability}%</span>
                    </div>
                  </div>
                </div>
              </div>

              <div className="flex justify-center pt-4">
                <button
                  type="submit"
                  disabled={isSubmitting || !name.trim() || !resourceId.trim()}
                  className="flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-500 text-white rounded-xl font-semibold disabled:opacity-50 disabled:cursor-not-allowed hover:from-blue-600 hover:to-purple-600 transition-all transform hover:scale-105 shadow-lg"
                >
                  {isSubmitting ? (
                    <>
                      <Loader className="w-5 h-5 animate-spin" />
                      Creating Test...
                    </>
                  ) : (
                    <>
                      <Plus className="w-5 h-5" />
                      Create Chaos Test
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        )}

      </div>
    </div>
  )
}

export default ChaosEngineering