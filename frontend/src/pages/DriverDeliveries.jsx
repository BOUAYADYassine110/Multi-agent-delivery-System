import { useState, useEffect, useRef } from 'react'
import { MapPin, Package, Play, CheckCircle } from 'lucide-react'
import StaticRouteMap from '../components/StaticRouteMap'

export default function DriverDeliveries() {
  useEffect(() => {
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'
    if (!document.querySelector('link[href*="leaflet.css"]')) {
      document.head.appendChild(link)
    }
    const script = document.createElement('script')
    script.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'
    if (!document.querySelector('script[src*="leaflet.js"]')) {
      document.body.appendChild(script)
    }
  }, [])

  const courierId = 1
  const [order, setOrder] = useState(null)
  const [isSimulating, setIsSimulating] = useState(false)
  const [simulationProgress, setSimulationProgress] = useState(0)
  const [driverPosition, setDriverPosition] = useState(null)
  const intervalRef = useRef(null)

  useEffect(() => {
    fetch(`/api/couriers/${courierId}/active-order`)
      .then(res => res.json())
      .then(data => setOrder(data.order))
  }, [])

  const completeOrder = () => {
    fetch(`/api/couriers/${courierId}/complete/${order.id}`, { method: 'POST' })
      .then(() => setOrder(null))
  }

  const startSimulation = () => {
    if (!order) return
    setIsSimulating(true)
    
    const pickupRoute = order.pickup_route_geometry || []
    const deliveryRoute = order.route_geometry || []
    const fullRoute = [...pickupRoute, ...deliveryRoute]
    
    if (fullRoute.length === 0) {
      alert('No route available')
      setIsSimulating(false)
      return
    }
    
    const estimatedDuration = (order.route_duration || 600) + 300
    const totalPoints = fullRoute.length
    const pointsPerUpdate = Math.max(1, Math.floor(totalPoints / estimatedDuration))
    let currentIndex = 0
    
    intervalRef.current = setInterval(() => {
      if (currentIndex >= totalPoints) {
        clearInterval(intervalRef.current)
        setIsSimulating(false)
        setSimulationProgress(100)
        fetch(`/api/couriers/${courierId}/complete/${order.id}`, { method: 'POST' })
          .then(() => setTimeout(() => setOrder(null), 1000))
        return
      }
      const [lng, lat] = fullRoute[currentIndex]
      setSimulationProgress(Math.round((currentIndex / totalPoints) * 100))
      setDriverPosition({ lat, lng })
      fetch(`/api/couriers/${courierId}/location`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ lat, lng })
      })
      currentIndex += pointsPerUpdate
    }, 1000)
  }

  useEffect(() => {
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [])

  return (
    <div className="animate-fade-in">
      <h1 className="text-4xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent mb-8">
        My Deliveries
      </h1>

      {!order ? (
        <div className="bg-white rounded-2xl shadow-xl p-12 text-center">
          <Package className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-800 mb-2">No Active Delivery</h2>
          <p className="text-gray-600">Accept an order to start</p>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="bg-white rounded-2xl shadow-xl p-6">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h3 className="text-2xl font-bold">Order #{order.tracking_number}</h3>
                <span className={`inline-block mt-2 px-4 py-2 rounded-full font-semibold ${
                  order.status === 'picked_up' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'
                }`}>{order.status}</span>
              </div>
              <div className="text-right">
                <p className="text-3xl font-bold text-orange-600">${order.price}</p>
                <p className="text-sm text-gray-500">{order.service_type}</p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-6">
              <div>
                <h4 className="font-semibold text-gray-500 text-sm mb-2">PICKUP</h4>
                <p className="font-bold text-gray-800">{order.sender_name}</p>
                <p className="text-gray-600 flex items-start gap-2">
                  <MapPin className="w-4 h-4 text-blue-500 mt-1" />
                  {order.sender_address}
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-500 text-sm mb-2">DELIVERY</h4>
                <p className="font-bold text-gray-800">{order.receiver_name}</p>
                <p className="text-gray-600 flex items-start gap-2">
                  <MapPin className="w-4 h-4 text-green-500 mt-1" />
                  {order.receiver_address}
                </p>
              </div>
            </div>
          </div>

          {order.sender_lat && order.receiver_lat && (
            <div className="bg-white rounded-2xl shadow-xl p-6">
              <h3 className="text-xl font-bold mb-4">Route</h3>
              <StaticRouteMap
                pickup={{ lat: order.sender_lat, lng: order.sender_lng }}
                delivery={{ lat: order.receiver_lat, lng: order.receiver_lng }}
                routeGeometry={order.route_geometry}
                driverPosition={driverPosition}
                driverStart={order.courier_start_lat ? { lat: order.courier_start_lat, lng: order.courier_start_lng } : null}
                pickupRoute={order.pickup_route_geometry}
              />
            </div>
          )}

          <div className="flex gap-4">
            {order.status === 'picked_up' && !isSimulating && (
              <button onClick={startSimulation} className="flex-1 bg-gradient-to-r from-orange-600 to-red-600 text-white py-4 rounded-xl font-bold text-lg shadow-xl hover:scale-105 transition-all flex items-center justify-center gap-2">
                <Play className="w-6 h-6" />
                Start Delivery Simulation
              </button>
            )}
            {isSimulating && (
              <div className="flex-1 bg-gray-100 rounded-xl p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold">Simulating delivery...</span>
                  <span className="font-bold text-orange-600">{simulationProgress}%</span>
                </div>
                <div className="w-full bg-gray-300 rounded-full h-3">
                  <div className="bg-gradient-to-r from-orange-600 to-red-600 h-3 rounded-full transition-all" style={{ width: `${simulationProgress}%` }} />
                </div>
              </div>
            )}
            {order.status === 'picked_up' && !isSimulating && (
              <button onClick={completeOrder} className="flex-1 bg-gradient-to-r from-green-600 to-emerald-600 text-white py-4 rounded-xl font-bold text-lg shadow-xl hover:scale-105 transition-all flex items-center justify-center gap-2">
                <CheckCircle className="w-6 h-6" />
                Mark as Delivered
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
