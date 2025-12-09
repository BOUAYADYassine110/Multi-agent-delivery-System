import { useState, useEffect } from 'react'
import { Package, TrendingUp, Clock, CheckCircle } from 'lucide-react'

export default function DriverDashboard() {
  const courierId = 1
  const [stats, setStats] = useState({ active: 0, pending: 0, completed: 0 })

  useEffect(() => {
    const fetchStats = async () => {
      const activeRes = await fetch(`/api/couriers/${courierId}/active-order`)
      const activeData = await activeRes.json()
      
      const ordersRes = await fetch('/api/orders/')
      const ordersData = await ordersRes.json()
      
      const today = new Date().toDateString()
      const completedToday = ordersData.filter(order => 
        order.status === 'delivered' && 
        new Date(order.updated_at).toDateString() === today
      ).length
      
      setStats({
        active: activeData.order ? 1 : 0,
        pending: activeData.pending_orders?.length || 0,
        completed: completedToday
      })
    }
    fetchStats()
  }, [])

  const statCards = [
    { label: 'Active Delivery', value: stats.active, icon: TrendingUp, color: 'from-blue-500 to-indigo-500' },
    { label: 'Pending Orders', value: stats.pending, icon: Clock, color: 'from-orange-500 to-red-500' },
    { label: 'Completed Today', value: stats.completed, icon: CheckCircle, color: 'from-green-500 to-emerald-500' }
  ]

  return (
    <div className="animate-fade-in">
      <h1 className="text-4xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent mb-8">
        Driver Dashboard
      </h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {statCards.map((stat, i) => (
          <div key={i} className="card p-6 hover:scale-105 transition-transform">
            <div className="flex items-center justify-between mb-4">
              <div className={`w-12 h-12 bg-gradient-to-br ${stat.color} rounded-xl flex items-center justify-center`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
              <div className="text-3xl font-bold text-gray-900">{stat.value}</div>
            </div>
            <div className="text-sm font-medium text-gray-600">{stat.label}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
