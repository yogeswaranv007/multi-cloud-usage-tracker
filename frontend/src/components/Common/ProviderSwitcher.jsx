// frontend/src/components/Common/ProviderSwitcher.jsx
import React, { useState, useEffect } from 'react'
import { Cloud, Check, AlertCircle } from 'lucide-react'
import ApiService from '../../services/ApiService'

const ProviderSwitcher = ({ currentProvider, onProviderChange }) => {
  const [providers, setProviders] = useState([])
  const [health, setHealth] = useState({})
  const [loading, setLoading] = useState(true)
  const [dropdownOpen, setDropdownOpen] = useState(false)

  useEffect(() => {
    loadProviders()
  }, [])

  const loadProviders = async () => {
    try {
      setLoading(true)
      const [providersData, healthData] = await Promise.all([
        ApiService.getAvailableProviders(),
        ApiService.getMultiCloudDashboard().catch(() => ({ health: {} }))
      ])
      
      setProviders(providersData.available_providers || [])
      setHealth(healthData.health || {})
    } catch (error) {
      console.error('Failed to load providers:', error)
    } finally {
      setLoading(false)
    }
  }

  const getProviderIcon = (provider) => {
    switch (provider?.toLowerCase()) {
      case 'aws':
        return '🟧'
      case 'azure':
        return '🔵'
      case 'all':
        return '☁️'
      default:
        return '❓'
    }
  }

  const getProviderHealth = (provider) => {
    const providerHealth = health.providers?.[provider]?.status || 'unknown'
    switch (providerHealth) {
      case 'healthy':
        return { color: 'text-green-500', icon: '●' }
      case 'degraded':
        return { color: 'text-yellow-500', icon: '●' }
      case 'unhealthy':
        return { color: 'text-red-500', icon: '●' }
      default:
        return { color: 'text-gray-400', icon: '●' }
    }
  }

  const providerOptions = [
    { value: 'all', label: 'All Providers', description: 'Multi-cloud view' },
    ...providers.map(provider => ({
      value: provider,
      label: provider.toUpperCase(),
      description: `${provider.charAt(0).toUpperCase() + provider.slice(1)} resources`
    }))
  ]

  if (loading) {
    return (
      <div className="flex items-center space-x-2 px-3 py-2 bg-gray-100 rounded-lg">
        <Cloud className="h-4 w-4 text-gray-400 animate-pulse" />
        <span className="text-sm text-gray-600">Loading...</span>
      </div>
    )
  }

  return (
    <div className="relative">
      <button
        onClick={() => setDropdownOpen(!dropdownOpen)}
        className="flex items-center space-x-2 px-4 py-2 bg-white border border-gray-300 rounded-lg shadow-sm hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
      >
        <span className="text-lg">{getProviderIcon(currentProvider)}</span>
        <div className="text-left">
          <div className="text-sm font-medium text-gray-900">
            {currentProvider === 'all' ? 'Multi-Cloud' : currentProvider?.toUpperCase()}
          </div>
          <div className="text-xs text-gray-500">
            {providers.length} provider{providers.length !== 1 ? 's' : ''} available
          </div>
        </div>
        <svg
          className={`w-4 h-4 text-gray-400 transform transition-transform ${
            dropdownOpen ? 'rotate-180' : ''
          }`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {dropdownOpen && (
        <>
          {/* Backdrop */}
          <div
            className="fixed inset-0 z-10"
            onClick={() => setDropdownOpen(false)}
          />
          
          {/* Dropdown */}
          <div className="absolute right-0 mt-2 w-64 bg-white border border-gray-200 rounded-lg shadow-lg z-20">
            <div className="p-3 border-b border-gray-200">
              <h3 className="text-sm font-semibold text-gray-900">Cloud Providers</h3>
              <p className="text-xs text-gray-500">Switch between cloud platforms</p>
            </div>
            
            <div className="py-2">
              {providerOptions.map((option) => {
                const healthInfo = option.value !== 'all' ? getProviderHealth(option.value) : null
                const isSelected = currentProvider === option.value
                
                return (
                  <button
                    key={option.value}
                    onClick={() => {
                      onProviderChange(option.value)
                      setDropdownOpen(false)
                    }}
                    className={`w-full flex items-center px-4 py-3 text-left hover:bg-gray-50 transition-colors ${
                      isSelected ? 'bg-blue-50' : ''
                    }`}
                  >
                    <span className="text-lg mr-3">{getProviderIcon(option.value)}</span>
                    
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <span className={`text-sm font-medium ${isSelected ? 'text-blue-700' : 'text-gray-900'}`}>
                          {option.label}
                        </span>
                        {isSelected && <Check className="h-4 w-4 text-blue-600" />}
                      </div>
                      <p className="text-xs text-gray-500">{option.description}</p>
                    </div>
                    
                    {healthInfo && (
                      <div className="flex items-center space-x-1">
                        <span className={`text-xs ${healthInfo.color}`}>
                          {healthInfo.icon}
                        </span>
                      </div>
                    )}
                  </button>
                )
              })}
            </div>
            
            {/* Health Summary */}
            <div className="p-3 border-t border-gray-200 bg-gray-50">
              <div className="flex justify-between items-center text-xs">
                <span className="text-gray-600">Overall Health:</span>
                <span className={`font-medium ${
                  health.overall_status === 'healthy' ? 'text-green-600' :
                  health.overall_status === 'degraded' ? 'text-yellow-600' :
                  health.overall_status === 'unhealthy' ? 'text-red-600' :
                  'text-gray-600'
                }`}>
                  {health.overall_status || 'Unknown'}
                </span>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}

export default ProviderSwitcher