import React, { useState, useEffect } from 'react'
import { Routes, Route, Link, useLocation } from 'react-router-dom'
import { LayoutDashboard, Activity, Bell, DollarSign, Brain, Zap, Menu, X, FileText } from 'lucide-react'
import ApiService from './services/ApiService'

import Dashboard from './components/Dashboard/Dashboard'
import Monitoring from './components/Monitoring/Monitoring'
import DetailedMonitoring from './components/Monitoring/DetailedMonitoring'
import Alerts from './components/Alerts/Alerts'
import Billing from './components/Billing/Billing'
import AIInsights from './components/AI/AIInsights'
import Logs from './components/Logs/Logs'
import ChaosEngineering from './components/Chaos/ChaosEngineering'

function Sidebar({ open, toggle }) {
  const location = useLocation()
  const nav = [
    { name: 'Dashboard', href: '/', icon: LayoutDashboard },
    { name: 'Monitoring', href: '/monitoring', icon: Activity },
    { name: 'Detailed Monitoring', href: '/detailed-monitoring', icon: Activity },
    { name: 'Alerts', href: '/alerts', icon: Bell },
    { name: 'Billing', href: '/billing', icon: DollarSign },
    { name: 'AI Insights', href: '/ai-insights', icon: Brain },
    { name: 'Logs', href: '/logs', icon: FileText },
    { name: 'Chaos Engineering', href: '/chaos', icon: Zap },
  ]
  return (
    <div className={`fixed inset-y-0 left-0 z-50 w-64 bg-gray-900 transform ${open ? 'translate-x-0' : '-translate-x-full'} transition-transform duration-200 ease-in-out lg:translate-x-0`}>
      <div className="flex items-center justify-between h-16 px-4 bg-gray-800">
        <h1 className="text-white text-lg font-semibold">Cloud Monitor</h1>
        <button onClick={toggle} className="lg:hidden text-white"><X className="h-6 w-6" /></button>
      </div>
      <nav className="mt-4">
        {nav.map(item => {
          const active = location.pathname === item.href
          const Icon = item.icon
          return (
            <Link key={item.name} to={item.href} className={`flex items-center px-4 py-3 text-sm ${active ? 'bg-gray-700 text-white' : 'text-gray-300 hover:bg-gray-700 hover:text-white'}`}>
              <Icon className="h-5 w-5 mr-3" />
              {item.name}
            </Link>
          )
        })}
      </nav>
      <div className="absolute bottom-4 left-4 right-4">
        <SystemHealth />
      </div>
    </div>
  )
}

function SystemHealth() {
  const [health, setHealth] = useState('checking...')
  useEffect(() => {
    const check = async () => {
      try { const data = await ApiService.getHealth(); setHealth(data.status || 'healthy') } catch { setHealth('unhealthy') }
    }
    check(); const id = setInterval(check, 30000); return () => clearInterval(id)
  }, [])
  const color = health === 'healthy' ? 'bg-emerald-600' : 'bg-rose-600'
  return (
    <div className="p-3 rounded bg-gray-800 text-gray-100">
      <div className="flex items-center justify-between">
        <span className="font-medium">System Health</span>
        <span className={`inline-block w-3 h-3 rounded-full ${color}`} />
      </div>
      <div className="text-xs text-gray-400 mt-1">Status: {health}</div>
    </div>
  )
}

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [notifications, setNotifications] = useState([])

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
    fetchNotifications(); const id = setInterval(fetchNotifications, 10000); return () => clearInterval(id)
  }, [])

  return (
    <div className="min-h-screen lg:pl-64">
      <div className="lg:hidden fixed top-2 left-2 z-50">
        <button onClick={() => setSidebarOpen(s => !s)} className="p-2 rounded bg-gray-900 text-white">
          <Menu className="h-5 w-5" />
        </button>
      </div>

      <Sidebar open={sidebarOpen} toggle={() => setSidebarOpen(o => !o)} />

      <main className="p-4 lg:p-8">
        <Header notifications={notifications} />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/monitoring" element={<Monitoring />} />
          <Route path="/detailed-monitoring" element={<DetailedMonitoring />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/billing" element={<Billing />} />
          <Route path="/ai-insights" element={<AIInsights />} />
          <Route path="/chaos" element={<ChaosEngineering />} />
          <Route path="/logs" element={<Logs />} />
        </Routes>
      </main>
    </div>
  )
}

function Header({ notifications }) {
  return (
    <div className="mb-6 flex items-center justify-between">
      <h2 className="text-2xl font-semibold text-gray-900">Cloud Monitor</h2>
      <div className="flex items-center gap-2">
        {notifications.map(n => (
          <span key={n.alert_id} className="px-2 py-1 text-xs rounded bg-amber-100 text-amber-800">
            {(n.alert_type || 'ALERT')}: {n.severity}
          </span>
        ))}
      </div>
    </div>
  )
}

