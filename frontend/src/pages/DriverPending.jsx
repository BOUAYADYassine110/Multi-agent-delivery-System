import { useState, useEffect } from 'react'
import { Package } from 'lucide-react'

export default function DriverPending() {
  const courierId = 1
  const [pendingOrders, setPendingOrders] = useState([])

  useEffect(() => {
    fetch(`/api/couriers/${courierId}/active-order`)
      .then(res => res.json())
      .then(data => {
        console.log('Full API response:', data)
        console.log('Pending orders array:', data.pending_orders)
        console.log('Array length:', data.pending_orders?.length)
        setPendingOrders(data.pending_orders || [])
      })
      .catch(err => console.error('Error fetching pending orders:', err))
  }, [])

  const acceptOrder = (orderId) => {
    fetch(`/api/couriers/${courierId}/accept/${orderId}`, { method: 'POST' })
      .then(() => window.location.href = '/driver/deliveries')
  }

  return (
    <div className="animate-fade-in">
      <h1 className="text-4xl font-bold bg-gradient-to-r from-orange-600 to-red-600 bg-clip-text text-transparent mb-8">
        Pending Orders
      </h1>

      {pendingOrders.length === 0 ? (
        <div className="bg-white rounded-2xl shadow-xl p-12 text-center">
          <Package className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-800 mb-2">No Pending Orders</h2>
          <p className="text-gray-600">All orders have been accepted</p>
        </div>
      ) : (
        <div className="space-y-4">
          {pendingOrders.map((order) => (
            <div key={order.id} className="bg-white rounded-2xl shadow-xl p-6 border border-gray-100">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-xl font-bold text-gray-800">Order #{order.tracking_number}</h3>
                  <span className="inline-block mt-2 px-4 py-2 rounded-full font-semibold bg-yellow-100 text-yellow-800">
                    Pending
                  </span>
                </div>
                <div className="text-right">
                  <p className="text-2xl font-bold text-orange-600">${order.price}</p>
                  <p className="text-sm text-gray-500">{order.service_type}</p>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div>
                  <h4 className="font-semibold text-gray-500 text-sm mb-1">PICKUP</h4>
                  <p className="font-bold text-gray-800">{order.sender_name}</p>
                  <p className="text-gray-600 text-sm">{order.sender_address}</p>
                </div>
                <div>
                  <h4 className="font-semibold text-gray-500 text-sm mb-1">DELIVERY</h4>
                  <p className="font-bold text-gray-800">{order.receiver_name}</p>
                  <p className="text-gray-600 text-sm">{order.receiver_address}</p>
                </div>
              </div>
              <button
                onClick={() => acceptOrder(order.id)}
                className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-3 rounded-xl font-bold shadow-xl hover:scale-105 transition-all"
              >
                Accept Order
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
