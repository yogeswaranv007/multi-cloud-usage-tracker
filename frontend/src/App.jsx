import React, { useState, useEffect } from 'react'
import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Activity, 
  Bell, 
  DollarSign, 
  Brain, 
  Zap, 
  Menu, 
  X, 
  FileText,
  Search,
  Settings,
  User,
  Wifi,
  Shield,
  Sparkles,
  RefreshCw
} from 'lucide-react'
import ApiService from './services/ApiService'

import Dashboard from './components/Dashboard/Dashboard'
import DetailedMonitoring from './components/Monitoring/DetailedMonitoring'
import Alerts from './components/Alerts/Alerts'
import Billing from './components/Billing/Billing'
import AIInsights from './components/AI/AIInsights'
import ComprehensiveAIDashboard from './components/AI/ComprehensiveAIDashboard'
import MultiCloudAI from './components/MultiCloudAI'
import Logs from './components/Logs/Logs'
import ChaosEngineering from './components/Chaos/ChaosEngineering'

function Sidebar({ open, toggle }) {
  const location = useLocation()
  const nav = [
    { name: 'Dashboard', href: '/', icon: LayoutDashboard, color: 'text-blue-600' },
    { name: 'Monitoring', href: '/monitoring', icon: Activity, color: 'text-emerald-600' },
    { name: 'Alerts', href: '/alerts', icon: Bell, color: 'text-amber-600' },
    { name: 'Billing', href: '/billing', icon: DollarSign, color: 'text-green-600' },
    { name: 'AI Intelligence', href: '/ai-intelligence', icon: Brain, color: 'text-purple-600' },
    { name: 'Logs', href: '/logs', icon: FileText, color: 'text-slate-600' },
    { name: 'Chaos Engineering', href: '/chaos', icon: Zap, color: 'text-rose-600' },
  ]

  return (
    <>
      {/* Backdrop overlay for mobile */}
      {open && (
        <div 
          className="fixed inset-0 bg-gray-900 bg-opacity-50 z-40 lg:hidden"
          onClick={toggle}
        />
      )}
      
      <div className={`fixed inset-y-0 left-0 z-50 w-72 bg-gradient-to-b from-gray-900 via-gray-800 to-gray-900 transform ${open ? 'translate-x-0' : '-translate-x-full'} transition-transform duration-300 ease-in-out lg:translate-x-0 shadow-2xl`}>
        {/* Header */}
        <div className="flex items-center justify-between h-20 px-6 bg-gray-800/50 backdrop-blur-sm border-b border-gray-700">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-white text-lg font-bold">Multi-Cloud Monitor</h1>
              <p className="text-gray-400 text-xs">AWS & Azure Edition</p>
            </div>
          </div>
          <button onClick={toggle} className="lg:hidden text-gray-400 hover:text-white transition-colors">
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="mt-6 px-4 space-y-2">
          {nav.map(item => {
            const active = location.pathname === item.href
            const Icon = item.icon
            return (
              <Link 
                key={item.name} 
                to={item.href} 
                onClick={() => window.innerWidth < 1024 && toggle()}
                className={`group flex items-center px-4 py-3 text-sm rounded-xl transition-all duration-200 ${
                  active 
                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg' 
                    : 'text-gray-300 hover:bg-gray-700/50 hover:text-white'
                }`}
              >
                <div className={`p-2 rounded-lg ${active ? 'bg-white/20' : 'bg-gray-700/50 group-hover:bg-gray-600/50'} transition-colors`}>
                  <Icon className={`h-4 w-4 ${active ? 'text-white' : item.color}`} />
                </div>
                <span className="ml-3 font-medium">{item.name}</span>
                {active && (
                  <div className="ml-auto w-2 h-2 bg-white rounded-full animate-pulse" />
                )}
              </Link>
            )
          })}
        </nav>

        {/* System Health */}
        <div className="absolute bottom-6 left-4 right-4">
          <SystemHealth />
        </div>
      </div>
    </>
  )
}

function SystemHealth() {
  const [health, setHealth] = useState('checking...')
  const [lastChecked, setLastChecked] = useState(new Date())
  
  useEffect(() => {
    const check = async () => {
      try { 
        const data = await ApiService.getHealth()
        setHealth(data.status || 'healthy')
        setLastChecked(new Date())
      } catch { 
        setHealth('unhealthy') 
        setLastChecked(new Date())
      }
    }
    check()
    const id = setInterval(check, 30000)
    return () => clearInterval(id)
  }, [])

  const getHealthColor = () => {
    switch(health) {
      case 'healthy': return 'from-green-500 to-emerald-600'
      case 'warning': return 'from-yellow-500 to-orange-600'
      case 'unhealthy': return 'from-red-500 to-rose-600'
      default: return 'from-gray-500 to-gray-600'
    }
  }

  const getHealthIcon = () => {
    switch(health) {
      case 'healthy': return <Wifi className="w-4 h-4" />
      case 'warning': return <Shield className="w-4 h-4" />
      case 'unhealthy': return <X className="w-4 h-4" />
      default: return <RefreshCw className="w-4 h-4 animate-spin" />
    }
  }

  return (
    <div className="p-4 rounded-xl bg-gray-800/50 backdrop-blur-sm border border-gray-700">
      <div className="flex items-center justify-between mb-3">
        <span className="text-white font-medium text-sm">System Health</span>
        <div className={`p-2 rounded-lg bg-gradient-to-r ${getHealthColor()}`}>
          <div className="text-white">
            {getHealthIcon()}
          </div>
        </div>
      </div>
      <div className="space-y-2">
        <div className="flex justify-between items-center">
          <span className="text-gray-400 text-xs">Status:</span>
          <span className={`text-xs font-medium ${
            health === 'healthy' ? 'text-green-400' : 
            health === 'warning' ? 'text-yellow-400' : 
            health === 'unhealthy' ? 'text-red-400' : 'text-gray-400'
          }`}>
            {health.charAt(0).toUpperCase() + health.slice(1)}
          </span>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-gray-400 text-xs">Last Check:</span>
          <span className="text-gray-300 text-xs">
            {lastChecked.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        </div>
      </div>
    </div>
  )
}

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false) // Start closed on mobile
  const [notifications, setNotifications] = useState([])
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    // Preload critical data for better performance
    ApiService.preloadCriticalData()
    
    const fetchNotifications = async () => {
      try {
        const alerts = await ApiService.getAlerts()
        const active = (alerts || []).filter(a => a.status === 'active').slice(0, 5)
        setNotifications(active)
      } catch {}
    }
    fetchNotifications()
    const id = setInterval(fetchNotifications, 10000)
    return () => clearInterval(id)
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-indigo-100 lg:pl-72">
      {/* Mobile menu button */}
      <div className="lg:hidden fixed top-4 left-4 z-50">
        <button 
          onClick={() => setSidebarOpen(true)} 
          className="p-3 rounded-xl bg-white shadow-lg text-gray-700 hover:text-gray-900 transition-colors border border-gray-200"
        >
          <Menu className="h-5 w-5" />
        </button>
      </div>

      <Sidebar open={sidebarOpen} toggle={() => setSidebarOpen(false)} />

      <main className="min-h-screen">
        <Header 
          notifications={notifications} 
          searchQuery={searchQuery}
          setSearchQuery={setSearchQuery}
        />
        <div className="px-4 lg:px-8 pb-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/monitoring" element={<DetailedMonitoring />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/billing" element={<Billing />} />
            <Route path="/ai-intelligence" element={<MultiCloudAI />} />
            <Route path="/chaos" element={<ChaosEngineering />} />
            <Route path="/logs" element={<Logs />} />
          </Routes>
        </div>
      </main>
    </div>
  )
}

function Header({ notifications, searchQuery, setSearchQuery }) {
  const location = useLocation()
  const [currentTime, setCurrentTime] = useState(new Date())

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  const getPageTitle = () => {
    switch(location.pathname) {
      case '/': return 'Dashboard'
      case '/monitoring': return 'Monitoring'
      case '/alerts': return 'Alerts'
      case '/billing': return 'Billing'
      case '/ai-intelligence': return 'AI Intelligence Hub'
      case '/logs': return 'Logs'
      case '/chaos': return 'Chaos Engineering'
      default: return 'Cloud Monitor'
    }
  }

  const getPageDescription = () => {
    switch(location.pathname) {
      case '/': return 'Overview of your cloud infrastructure'
      case '/monitoring': return 'Real-time system monitoring and metrics'
      case '/alerts': return 'Active alerts and notifications'
      case '/billing': return 'Cost analysis and billing information'
      case '/ai-intelligence': return 'Comprehensive AI monitoring, optimization, and intelligent insights'
      case '/logs': return 'System logs and debugging information'
      case '/chaos': return 'Chaos engineering and resilience testing'
      default: return 'Monitor and manage your cloud infrastructure'
    }
  }

  return (
    <div className="bg-white/80 backdrop-blur-sm border-b border-gray-200 shadow-sm">
      <div className="px-4 lg:px-8 py-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex-1">
            <h1 className="text-3xl font-bold text-gray-900 mb-1">{getPageTitle()}</h1>
            <p className="text-gray-600">{getPageDescription()}</p>
          </div>
          
          <div className="flex items-center gap-4">
            {/* Search Bar */}
            <div className="hidden md:block relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Search..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 pr-4 py-2 w-64 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white/50"
              />
            </div>

            {/* Time Display */}
            <div className="hidden lg:block text-right">
              <div className="text-sm font-medium text-gray-900">
                {currentTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </div>
              <div className="text-xs text-gray-500">
                {currentTime.toLocaleDateString([], { weekday: 'short', month: 'short', day: 'numeric' })}
              </div>
            </div>

            {/* User Menu */}
            <div className="flex items-center gap-2">
              <button className="p-2 rounded-lg bg-gray-100 hover:bg-gray-200 transition-colors">
                <Settings className="w-4 h-4 text-gray-600" />
              </button>
              <button className="p-2 rounded-lg bg-blue-100 hover:bg-blue-200 transition-colors">
                <User className="w-4 h-4 text-blue-600" />
              </button>
            </div>
          </div>
        </div>

        {/* Notifications Bar */}
        {notifications.length > 0 && (
          <div className="flex items-center gap-2 overflow-x-auto pb-2">
            <Bell className="w-4 h-4 text-amber-600 flex-shrink-0" />
            <div className="flex gap-2">
              {notifications.map(n => (
                <div 
                  key={n.alert_id} 
                  className="flex items-center gap-2 px-3 py-1.5 text-xs rounded-full bg-amber-100 text-amber-800 border border-amber-200 whitespace-nowrap"
                >
                  <div className="w-1.5 h-1.5 bg-amber-600 rounded-full animate-pulse" />
                  <span className="font-medium">{(n.alert_type || 'ALERT')}</span>
                  <span>•</span>
                  <span>{n.severity}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

