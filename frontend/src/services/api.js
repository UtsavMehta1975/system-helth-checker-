import axios from 'axios'

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.VUE_APP_API_URL || 'http://localhost:8000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('API Request Error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message)
    
    // Handle specific error cases
    if (error.response?.status === 404) {
      console.error('Resource not found')
    } else if (error.response?.status === 500) {
      console.error('Server error')
    } else if (error.code === 'ECONNABORTED') {
      console.error('Request timeout')
    }
    
    return Promise.reject(error)
  }
)

// API methods
export const machineAPI = {
  // Get all machines with latest health reports
  getMachines: (params = {}) => {
    return api.get('/machines', { params })
  },
  
  // Get specific machine details
  getMachine: (machineId) => {
    return api.get(`/machines/${machineId}`)
  },
  
  // Get machine statistics
  getStats: () => {
    return api.get('/machines/stats')
  },
  
  // Export machines as CSV
  exportCSV: (params = {}) => {
    return api.get('/machines/export', { 
      params,
      responseType: 'blob'
    })
  }
}

export const reportAPI = {
  // Submit health report (for agents)
  submitReport: (reportData) => {
    return api.post('/report', reportData)
  },
  
  // Get latest report for a machine
  getLatestReport: (machineId) => {
    return api.get(`/report/${machineId}/latest`)
  },
  
  // Get report history for a machine
  getReportHistory: (machineId, limit = 10) => {
    return api.get(`/report/${machineId}/history`, {
      params: { limit }
    })
  }
}

export const healthAPI = {
  // Health check endpoint
  checkHealth: () => {
    return api.get('/health', { baseURL: process.env.VUE_APP_API_URL || 'http://localhost:8000' })
  }
}

// Utility functions
export const formatDate = (dateString) => {
  if (!dateString) return 'Never'
  const date = new Date(dateString)
  return date.toLocaleString()
}

export const formatRelativeTime = (dateString) => {
  if (!dateString) return 'Never'
  const date = new Date(dateString)
  const now = new Date()
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)
  
  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins} minutes ago`
  if (diffHours < 24) return `${diffHours} hours ago`
  if (diffDays < 7) return `${diffDays} days ago`
  
  return date.toLocaleDateString()
}

export const getStatusIcon = (status) => {
  if (status === true) return 'pi pi-check-circle status-healthy'
  if (status === false) return 'pi pi-times-circle status-error'
  return 'pi pi-question-circle status-warning'
}

export const getStatusText = (status) => {
  if (status === true) return 'Healthy'
  if (status === false) return 'Issue'
  return 'Unknown'
}

export const getStatusSeverity = (status) => {
  if (status === true) return 'success'
  if (status === false) return 'danger'
  return 'warning'
}

export default api
