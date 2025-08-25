<template>
  <div id="app">
    <Toast />
    <ConfirmDialog />
    
    <div class="app-container">
      <!-- Header -->
      <header class="app-header">
        <div class="header-content">
          <h1 class="app-title">
            <i class="pi pi-shield"></i>
            System Health Monitor
          </h1>
          <div class="header-actions">
            <span class="last-updated">
              Last Updated: {{ lastUpdated }}
            </span>
            <Button 
              icon="pi pi-refresh" 
              @click="refreshData"
              :loading="loading"
              class="p-button-text"
            />
          </div>
        </div>
      </header>

      <!-- Main Content -->
      <main class="app-main">
        <router-view />
      </main>

      <!-- Footer -->
      <footer class="app-footer">
        <p>&copy; 2024 System Health Monitoring Suite</p>
      </footer>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useToast } from 'primevue/usetoast'
import api from './services/api'

export default {
  name: 'App',
  setup() {
    const toast = useToast()
    const loading = ref(false)
    const lastUpdated = ref('Never')

    const refreshData = async () => {
      loading.value = true
      try {
        // Trigger a global refresh event
        window.dispatchEvent(new CustomEvent('refresh-data'))
        lastUpdated.value = new Date().toLocaleTimeString()
        toast.add({
          severity: 'success',
          summary: 'Success',
          detail: 'Data refreshed successfully',
          life: 3000
        })
      } catch (error) {
        toast.add({
          severity: 'error',
          summary: 'Error',
          detail: 'Failed to refresh data',
          life: 3000
        })
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      // Set initial last updated time
      lastUpdated.value = new Date().toLocaleTimeString()
    })

    return {
      loading,
      lastUpdated,
      refreshData
    }
  }
}
</script>

<style>
/* Global styles */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background-color: #f8f9fa;
  color: #495057;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

/* Header styles */
.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1rem 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
}

.app-title {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.5rem;
  font-weight: 600;
}

.app-title i {
  font-size: 1.8rem;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.last-updated {
  font-size: 0.875rem;
  opacity: 0.9;
}

/* Main content styles */
.app-main {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

/* Footer styles */
.app-footer {
  background-color: #e9ecef;
  padding: 1rem 2rem;
  text-align: center;
  color: #6c757d;
  font-size: 0.875rem;
}

/* Responsive design */
@media (max-width: 768px) {
  .app-header {
    padding: 1rem;
  }
  
  .header-content {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
  
  .app-main {
    padding: 1rem;
  }
  
  .app-title {
    font-size: 1.25rem;
  }
}

/* PrimeVue customizations */
.p-datatable .p-datatable-header {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-bottom: none;
}

.p-card {
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  border: none;
}

.p-button.p-button-text {
  color: white;
}

.p-button.p-button-text:hover {
  background: rgba(255,255,255,0.1);
}

/* Status indicators */
.status-healthy {
  color: #28a745;
}

.status-warning {
  color: #ffc107;
}

.status-error {
  color: #dc3545;
}

/* Loading states */
.loading-overlay {
  position: relative;
  opacity: 0.6;
  pointer-events: none;
}

.loading-spinner {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 1000;
}
</style>
