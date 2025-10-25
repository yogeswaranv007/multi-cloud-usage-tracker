// frontend/src/components/Azure/AzureResources.jsx
import React, { useState, useEffect } from 'react'
import { Play, Square, RotateCw, Server, AlertCircle, Activity, DollarSign } from 'lucide-react'
import ApiService from '../../services/ApiService'

const AzureResources = () => {
  const [vms, setVms] = useState([])
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [actionLoading, setActionLoading] = useState({})
  const [selectedVm, setSelectedVm] = useState(null)
  const [vmMetrics, setVmMetrics] = useState(null)

  useEffect(() => {
    loadAzureData()
  }, [])

  const loadAzureData = async () => {
    try {
      setLoading(true)
      setError(null)
      
      const [vmsResponse, summaryResponse] = await Promise.all([
        ApiService.getAzureVMs(),
        ApiService.getAzureVMSummary()
      ])
      
      setVms(vmsResponse)
      setSummary(summaryResponse)
    } catch (err) {
      setError(err.message || 'Failed to load Azure resources')
      console.error('Azure resources load error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleVmAction = async (action, resourceGroup, vmName) => {
    const actionKey = `${action}-${resourceGroup}-${vmName}`
    
    try {
      setActionLoading(prev => ({ ...prev, [actionKey]: true }))
      
      let result
      switch (action) {
        case 'start':
          result = await ApiService.startAzureVM(resourceGroup, vmName)
          break
        case 'stop':
          result = await ApiService.stopAzureVM(resourceGroup, vmName)
          break
        case 'restart':
          result = await ApiService.restartAzureVM(resourceGroup, vmName)
          break
        default:
          throw new Error(`Unknown action: ${action}`)
      }
      
      if (result.success) {
        // Refresh the VM list after successful action
        await loadAzureData()
      } else {
        throw new Error(result.message || 'Action failed')
      }
    } catch (err) {
      setError(`Failed to ${action} VM: ${err.message}`)
    } finally {
      setActionLoading(prev => ({ ...prev, [actionKey]: false }))
    }
  }

  const loadVmMetrics = async (resourceGroup, vmName) => {
    try {
      const metrics = await ApiService.getAzureVMMetrics(resourceGroup, vmName, 1)
      setVmMetrics(metrics)
      setSelectedVm(`${resourceGroup}/${vmName}`)
    } catch (err) {
      setError(`Failed to load VM metrics: ${err.message}`)
    }
  }

  const getStateColor = (state) => {
    switch (state?.toLowerCase()) {
      case 'vm running':
      case 'running':
        return 'text-green-600 bg-green-100'
      case 'vm stopped':
      case 'vm deallocated':
      case 'stopped':
        return 'text-red-600 bg-red-100'
      case 'vm starting':
      case 'starting':
        return 'text-blue-600 bg-blue-100'
      case 'vm stopping':
      case 'stopping':
        return 'text-yellow-600 bg-yellow-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  const canStart = (state) => ['vm stopped', 'vm deallocated', 'stopped'].includes(state?.toLowerCase())
  const canStop = (state) => ['vm running', 'running'].includes(state?.toLowerCase())
  const canRestart = (state) => ['vm running', 'running'].includes(state?.toLowerCase())

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <RotateCw className="h-8 w-8 animate-spin mx-auto mb-2 text-blue-500" />
          <p className="text-gray-600">Loading Azure resources...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Azure Resources</h1>
          <p className="text-gray-600">Manage your Azure Virtual Machines</p>
        </div>
        <button
          onClick={loadAzureData}
          className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          <RotateCw className="h-4 w-4 mr-2" />
          Refresh
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center">
            <AlertCircle className="h-5 w-5 text-red-500 mr-2" />
            <p className="text-red-700">{error}</p>
          </div>
          <button 
            onClick={() => setError(null)}
            className="mt-2 px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Summary Cards */}
      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
            <div className="flex items-center">
              <div className="p-3 bg-blue-100 rounded-lg">
                <Server className="h-6 w-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total VMs</p>
                <p className="text-2xl font-semibold text-gray-900">{summary.total_vms || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
            <div className="flex items-center">
              <div className="p-3 bg-green-100 rounded-lg">
                <Play className="h-6 w-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Running</p>
                <p className="text-2xl font-semibold text-gray-900">{summary.running_vms || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
            <div className="flex items-center">
              <div className="p-3 bg-red-100 rounded-lg">
                <Square className="h-6 w-6 text-red-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Stopped</p>
                <p className="text-2xl font-semibold text-gray-900">{summary.stopped_vms || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
            <div className="flex items-center">
              <div className="p-3 bg-purple-100 rounded-lg">
                <DollarSign className="h-6 w-6 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Est. Monthly Cost</p>
                <p className="text-2xl font-semibold text-gray-900">${summary.estimated_cost || '0.00'}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* VMs List */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-lg font-semibold text-gray-900">Virtual Machines</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Name
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Resource Group
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Size
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  State
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Location
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {vms.length > 0 ? (
                vms.map((vm) => (
                  <tr key={vm.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <Server className="h-5 w-5 text-gray-400 mr-3" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">{vm.name}</div>
                          <div className="text-sm text-gray-500">🔵 Azure VM</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {vm.resource_group}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {vm.size}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStateColor(vm.power_state)}`}>
                        {vm.power_state}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {vm.location}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      <div className="flex space-x-2">
                        <button
                          onClick={() => handleVmAction('start', vm.resource_group, vm.name)}
                          disabled={!canStart(vm.power_state) || actionLoading[`start-${vm.resource_group}-${vm.name}`]}
                          className={`p-2 rounded ${
                            canStart(vm.power_state)
                              ? 'text-green-600 hover:bg-green-50 hover:text-green-700'
                              : 'text-gray-300 cursor-not-allowed'
                          }`}
                          title="Start VM"
                        >
                          <Play className="h-4 w-4" />
                        </button>
                        
                        <button
                          onClick={() => handleVmAction('stop', vm.resource_group, vm.name)}
                          disabled={!canStop(vm.power_state) || actionLoading[`stop-${vm.resource_group}-${vm.name}`]}
                          className={`p-2 rounded ${
                            canStop(vm.power_state)
                              ? 'text-red-600 hover:bg-red-50 hover:text-red-700'
                              : 'text-gray-300 cursor-not-allowed'
                          }`}
                          title="Stop VM"
                        >
                          <Square className="h-4 w-4" />
                        </button>
                        
                        <button
                          onClick={() => handleVmAction('restart', vm.resource_group, vm.name)}
                          disabled={!canRestart(vm.power_state) || actionLoading[`restart-${vm.resource_group}-${vm.name}`]}
                          className={`p-2 rounded ${
                            canRestart(vm.power_state)
                              ? 'text-blue-600 hover:bg-blue-50 hover:text-blue-700'
                              : 'text-gray-300 cursor-not-allowed'
                          }`}
                          title="Restart VM"
                        >
                          <RotateCw className="h-4 w-4" />
                        </button>
                        
                        <button
                          onClick={() => loadVmMetrics(vm.resource_group, vm.name)}
                          className="p-2 rounded text-purple-600 hover:bg-purple-50 hover:text-purple-700"
                          title="View Metrics"
                        >
                          <Activity className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="px-6 py-4 text-center text-gray-500">
                    No Azure VMs found. {summary?.demo_mode && '(Running in demo mode)'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* VM Metrics Modal */}
      {selectedVm && vmMetrics && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  VM Metrics: {selectedVm}
                </h3>
                <button
                  onClick={() => {
                    setSelectedVm(null)
                    setVmMetrics(null)
                  }}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ✕
                </button>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <h4 className="font-medium text-blue-900">CPU Usage</h4>
                  <p className="text-2xl font-bold text-blue-600">
                    {vmMetrics.metrics?.cpu?.stats?.current?.toFixed(1) || '0.0'}%
                  </p>
                  <p className="text-sm text-blue-700">
                    Avg: {vmMetrics.metrics?.cpu?.stats?.average?.toFixed(1) || '0.0'}%
                  </p>
                </div>
                
                <div className="bg-green-50 p-4 rounded-lg">
                  <h4 className="font-medium text-green-900">Memory Usage</h4>
                  <p className="text-2xl font-bold text-green-600">
                    {vmMetrics.metrics?.memory?.stats?.current?.toFixed(1) || '0.0'}%
                  </p>
                  <p className="text-sm text-green-700">
                    Avg: {vmMetrics.metrics?.memory?.stats?.average?.toFixed(1) || '0.0'}%
                  </p>
                </div>
                
                <div className="bg-purple-50 p-4 rounded-lg">
                  <h4 className="font-medium text-purple-900">Network I/O</h4>
                  <p className="text-sm text-purple-600">
                    In: {((vmMetrics.metrics?.network?.network_in_total || 0) / 1024 / 1024).toFixed(1)} MB
                  </p>
                  <p className="text-sm text-purple-600">
                    Out: {((vmMetrics.metrics?.network?.network_out_total || 0) / 1024 / 1024).toFixed(1)} MB
                  </p>
                </div>
              </div>
              
              <div className="mt-6 text-center">
                <button
                  onClick={() => {
                    setSelectedVm(null)
                    setVmMetrics(null)
                  }}
                  className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default AzureResources