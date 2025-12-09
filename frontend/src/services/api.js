import axios from 'axios'

const API_BASE = '/api'

axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    
    const message = error.response?.data?.detail || error.message || 'An error occurred'
    console.error('API Error:', message)
    
    return Promise.reject({
      message,
      status: error.response?.status,
      errors: error.response?.data?.errors
    })
  }
)

const handleRequest = async (requestFn) => {
  try {
    return await requestFn()
  } catch (error) {
    throw error
  }
}

export const api = {
  // Auth
  login: (data) => handleRequest(() => axios.post(`${API_BASE}/auth/login`, data)),
  register: (data) => handleRequest(() => axios.post(`${API_BASE}/auth/register`, data)),
  getMe: () => handleRequest(() => axios.get(`${API_BASE}/auth/me`)),
  
  // Orders
  createOrder: (data) => handleRequest(() => axios.post(`${API_BASE}/orders/`, data)),
  getOrders: () => handleRequest(() => axios.get(`${API_BASE}/orders/`)),
  getOrder: (id) => handleRequest(() => axios.get(`${API_BASE}/orders/${id}`)),
  trackOrder: (trackingNumber) => handleRequest(() => axios.get(`${API_BASE}/orders/tracking/${trackingNumber}`)),
  getTrackingEvents: (orderId) => handleRequest(() => axios.get(`${API_BASE}/tracking/${orderId}`)),
  calculatePrice: (data) => handleRequest(() => axios.post(`${API_BASE}/pricing/calculate`, data)),
  getAgentStatus: () => handleRequest(() => axios.get(`${API_BASE}/agents/status`))
}
