import React, { useState, useEffect } from 'react'

const SimpleCloudDashboard = () => {
  const [currentProvider, setCurrentProvider] = useState('aws') // 'aws' or 'azure'
  const [ec2Instances, setEc2Instances] = useState([])
  const [azureVms, setAzureVms] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  // Fetch AWS EC2 instances
  const fetchEc2Instances = async () => {
    try {
      setLoading(true)
      const response = await fetch('http://localhost:8000/api/aws/ec2/instances')
      const data = await response.json()
      setEc2Instances(data.instances || [])
      setError(null)
    } catch (err) {
      console.error('Error fetching EC2 instances:', err)
      setError('Failed to fetch AWS EC2 instances')
      // Demo data fallback
      setEc2Instances([
        {
          id: 'i-demo1',
          name: 'Demo Web Server',
          state: 'running',
          instance_type: 't2.micro',
          public_ip: '52.91.123.456',
          private_ip: '172.31.0.123',
          launch_time: new Date().toISOString(),
          tags: { Environment: 'Demo', Purpose: 'Web Server' }
        },
        {
          id: 'i-demo2', 
          name: 'Demo Database',
          state: 'running',
          instance_type: 't3.small',
          public_ip: null,
          private_ip: '172.31.0.124',
          launch_time: new Date(Date.now() - 86400000).toISOString(),
          tags: { Environment: 'Demo', Purpose: 'Database' }
        }
      ])
    } finally {
      setLoading(false)
    }
  }

  // Fetch Azure VMs
  const fetchAzureVms = async () => {
    try {
      setLoading(true)
      const response = await fetch('http://localhost:8000/api/azure/vms')
      const data = await response.json()
      setAzureVms(data.vms || [])
      setError(null)
    } catch (err) {
      console.error('Error fetching Azure VMs:', err)
      setError('Failed to fetch Azure VMs')
      // Demo data fallback
      setAzureVms([
        {
          id: '/subscriptions/.../demo-vm-1',
          name: 'demo-web-vm',
          status: 'PowerState/running',
          vm_size: 'Standard_B1s',
          location: 'East US',
          resource_group: 'demo-rg',
          public_ip: '40.121.234.567',
          private_ip: '10.0.0.4',
          os_type: 'Linux',
          created_time: new Date().toISOString()
        },
        {
          id: '/subscriptions/.../demo-vm-2',
          name: 'demo-db-vm',
          status: 'PowerState/running',
          vm_size: 'Standard_B2s',
          location: 'East US',
          resource_group: 'demo-rg',
          public_ip: null,
          private_ip: '10.0.0.5',
          os_type: 'Windows',
          created_time: new Date(Date.now() - 172800000).toISOString()
        }
      ])
    } finally {
      setLoading(false)
    }
  }

  // Load data when provider changes
  useEffect(() => {
    if (currentProvider === 'aws') {
      fetchEc2Instances()
    } else if (currentProvider === 'azure') {
      fetchAzureVms()
    }
  }, [currentProvider])

  // Toggle between providers
  const toggleProvider = () => {
    setCurrentProvider(currentProvider === 'aws' ? 'azure' : 'aws')
  }

  // Get status color
  const getStatusColor = (status) => {
    if (status === 'running' || status === 'PowerState/running') return 'text-green-600'
    if (status === 'stopped' || status === 'PowerState/stopped') return 'text-red-600'
    if (status === 'pending' || status === 'PowerState/starting') return 'text-yellow-600'
    return 'text-gray-600'
  }

  // Get status icon
  const getStatusIcon = (status) => {
    if (status === 'running' || status === 'PowerState/running') return '🟢'
    if (status === 'stopped' || status === 'PowerState/stopped') return '🔴'
    if (status === 'pending' || status === 'PowerState/starting') return '🟡'
    return '⚪'
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header with Toggle Switch */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Cloud Monitor Dashboard</h1>
              <p className="text-gray-600 mt-2">Monitor your cloud resources across platforms</p>
            </div>
            
            {/* Cloud Provider Toggle Switch */}
            <div className="flex items-center space-x-4">
              <span className={`text-sm font-medium ${currentProvider === 'aws' ? 'text-blue-600' : 'text-gray-400'}`}>
                AWS
              </span>
              
              <button
                onClick={toggleProvider}
                className={`relative inline-flex h-8 w-16 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 ${
                  currentProvider === 'azure' 
                    ? 'bg-blue-600' 
                    : 'bg-orange-500'
                }`}
              >
                <span
                  className={`inline-block h-6 w-6 transform rounded-full bg-white transition-transform ${
                    currentProvider === 'azure' ? 'translate-x-9' : 'translate-x-1'
                  }`}
                />
              </button>
              
              <span className={`text-sm font-medium ${currentProvider === 'azure' ? 'text-blue-600' : 'text-gray-400'}`}>
                Azure
              </span>
            </div>
          </div>
        </div>

        {/* Current Provider Banner */}
        <div className={`mb-6 rounded-lg p-4 ${
          currentProvider === 'aws' 
            ? 'bg-orange-50 border border-orange-200' 
            : 'bg-blue-50 border border-blue-200'
        }`}>
          <div className="flex items-center">
            <div className={`flex-shrink-0 ${
              currentProvider === 'aws' ? 'text-orange-600' : 'text-blue-600'
            }`}>
              {currentProvider === 'aws' ? (
                <svg className="h-8 w-8" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M18.75 12.75h1.5a.75.75 0 000-1.5h-1.5a.75.75 0 000 1.5zM12 6a.75.75 0 01.75-.75h7.5a.75.75 0 010 1.5h-7.5A.75.75 0 0112 6zM12 18a.75.75 0 01.75-.75h7.5a.75.75 0 010 1.5h-7.5A.75.75 0 0112 18zM3.75 6.75h1.5a.75.75 0 100-1.5h-1.5a.75.75 0 000 1.5zM5.25 18.75h-1.5a.75.75 0 010-1.5h1.5a.75.75 0 010 1.5zM3 12a.75.75 0 01.75-.75h7.5a.75.75 0 010 1.5h-7.5A.75.75 0 013 12z"/>
                </svg>
              ) : (
                <svg className="h-8 w-8" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 2L13.09 8.26L22 9L13.09 9.74L12 16L10.91 9.74L2 9L10.91 8.26L12 2Z"/>
                </svg>
              )}
            </div>
            <div className="ml-3">
              <h3 className={`text-lg font-medium ${
                currentProvider === 'aws' ? 'text-orange-900' : 'text-blue-900'
              }`}>
                Currently viewing: {currentProvider === 'aws' ? 'Amazon Web Services' : 'Microsoft Azure'}
              </h3>
              <p className={`text-sm ${
                currentProvider === 'aws' ? 'text-orange-700' : 'text-blue-700'
              }`}>
                {currentProvider === 'aws' 
                  ? 'Showing EC2 instances and AWS resources' 
                  : 'Showing Virtual Machines and Azure resources'
                }
              </p>
            </div>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 rounded-md bg-red-50 p-4 border border-red-200">
            <div className="text-sm text-red-700">
              ⚠️ {error} (Showing demo data instead)
            </div>
          </div>
        )}

        {/* Loading Indicator */}
        {loading && (
          <div className="text-center py-8">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
            <p className="mt-2 text-gray-600">Loading {currentProvider.toUpperCase()} resources...</p>
          </div>
        )}

        {/* Resources Grid */}
        {!loading && (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2 xl:grid-cols-3">
            {currentProvider === 'aws' && ec2Instances.map((instance) => (
              <div key={instance.id} className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">
                    {instance.name || instance.id}
                  </h3>
                  <div className="flex items-center space-x-2">
                    <span>{getStatusIcon(instance.state)}</span>
                    <span className={`text-sm font-medium ${getStatusColor(instance.state)}`}>
                      {instance.state}
                    </span>
                  </div>
                </div>
                
                <div className="space-y-2 text-sm text-gray-600">
                  <div><strong>Instance ID:</strong> {instance.id}</div>
                  <div><strong>Type:</strong> {instance.instance_type}</div>
                  <div><strong>Public IP:</strong> {instance.public_ip || 'None'}</div>
                  <div><strong>Private IP:</strong> {instance.private_ip}</div>
                  <div><strong>Launch Time:</strong> {new Date(instance.launch_time).toLocaleDateString()}</div>
                </div>

                {instance.tags && (
                  <div className="mt-4">
                    <div className="text-xs font-medium text-gray-500 mb-2">Tags:</div>
                    <div className="flex flex-wrap gap-1">
                      {Object.entries(instance.tags).map(([key, value]) => (
                        <span key={key} className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-blue-100 text-blue-800">
                          {key}: {value}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}

            {currentProvider === 'azure' && azureVms.map((vm) => (
              <div key={vm.id} className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">
                    {vm.name}
                  </h3>
                  <div className="flex items-center space-x-2">
                    <span>{getStatusIcon(vm.status)}</span>
                    <span className={`text-sm font-medium ${getStatusColor(vm.status)}`}>
                      {vm.status?.replace('PowerState/', '') || 'unknown'}
                    </span>
                  </div>
                </div>
                
                <div className="space-y-2 text-sm text-gray-600">
                  <div><strong>Resource Group:</strong> {vm.resource_group}</div>
                  <div><strong>Size:</strong> {vm.vm_size}</div>
                  <div><strong>Location:</strong> {vm.location}</div>
                  <div><strong>OS Type:</strong> {vm.os_type}</div>
                  <div><strong>Public IP:</strong> {vm.public_ip || 'None'}</div>
                  <div><strong>Private IP:</strong> {vm.private_ip}</div>
                  <div><strong>Created:</strong> {new Date(vm.created_time).toLocaleDateString()}</div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {!loading && ((currentProvider === 'aws' && ec2Instances.length === 0) || 
                     (currentProvider === 'azure' && azureVms.length === 0)) && (
          <div className="text-center py-12">
            <div className="text-gray-400 text-6xl mb-4">
              {currentProvider === 'aws' ? '🟧' : '🔷'}
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No {currentProvider.toUpperCase()} resources found
            </h3>
            <p className="text-gray-600">
              {currentProvider === 'aws' 
                ? 'No EC2 instances are currently available in your AWS account.'
                : 'No Virtual Machines are currently available in your Azure subscription.'
              }
            </p>
          </div>
        )}

        {/* Footer */}
        <div className="mt-12 text-center text-sm text-gray-500">
          <p>Cloud Monitor Dashboard - Switch between AWS and Azure using the toggle above</p>
        </div>
      </div>
    </div>
  )
}

export default SimpleCloudDashboard