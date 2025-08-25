<template>
  <div class="dashboard">
    <!-- Statistics Cards -->
    <div class="stats-grid">
      <Card class="stat-card">
        <template #content>
          <div class="stat-content">
            <div class="stat-icon">
              <i class="pi pi-desktop"></i>
            </div>
            <div class="stat-info">
              <h3>{{ stats.total_machines || 0 }}</h3>
              <p>Total Machines</p>
            </div>
          </div>
        </template>
      </Card>

      <Card class="stat-card">
        <template #content>
          <div class="stat-content">
            <div class="stat-icon healthy">
              <i class="pi pi-check-circle"></i>
            </div>
            <div class="stat-info">
              <h3>{{ stats.machines_healthy || 0 }}</h3>
              <p>Healthy</p>
            </div>
          </div>
        </template>
      </Card>

      <Card class="stat-card">
        <template #content>
          <div class="stat-content">
            <div class="stat-icon warning">
              <i class="pi pi-exclamation-triangle"></i>
            </div>
            <div class="stat-info">
              <h3>{{ stats.machines_with_issues || 0 }}</h3>
              <p>With Issues</p>
            </div>
          </div>
        </template>
      </Card>

      <Card class="stat-card">
        <template #content>
          <div class="stat-content">
            <div class="stat-icon info">
              <i class="pi pi-chart-pie"></i>
            </div>
            <div class="stat-info">
              <h3>{{ healthPercentage }}%</h3>
              <p>Health Rate</p>
            </div>
          </div>
        </template>
      </Card>
    </div>

    <!-- Filters and Actions -->
    <Card class="filters-card">
      <template #content>
        <div class="filters-content">
          <div class="filters-left">
            <div class="filter-group">
              <label>Operating System:</label>
              <Dropdown
                v-model="filters.os"
                :options="osOptions"
                optionLabel="label"
                optionValue="value"
                placeholder="All OS"
                class="filter-dropdown"
                @change="applyFilters"
              />
            </div>
            
            <div class="filter-group">
              <label>Health Status:</label>
              <Dropdown
                v-model="filters.has_issues"
                :options="healthOptions"
                optionLabel="label"
                optionValue="value"
                placeholder="All Status"
                class="filter-dropdown"
                @change="applyFilters"
              />
            </div>
          </div>
          
          <div class="filters-right">
            <Button
              icon="pi pi-download"
              label="Export CSV"
              @click="exportData"
              :loading="exporting"
              class="p-button-outlined"
            />
            <Button
              icon="pi pi-refresh"
              label="Refresh"
              @click="loadData"
              :loading="loading"
              class="p-button-outlined"
            />
          </div>
        </div>
      </template>
    </Card>

    <!-- Machines Table -->
    <Card class="table-card">
      <template #content>
        <div class="table-container">
          <DataTable
            :value="machines"
            :loading="loading"
            :paginator="true"
            :rows="10"
            :rowsPerPageOptions="[10, 25, 50, 100]"
            paginatorTemplate="FirstPageLink PrevPageLink PageLinks NextPageLink LastPageLink CurrentPageReport RowsPerPageDropdown"
            currentPageReportTemplate="Showing {first} to {last} of {totalRecords} machines"
            :totalRecords="totalCount"
            :lazy="true"
            @page="onPageChange"
            @sort="onSort"
            sortMode="single"
            class="machines-table"
            stripedRows
            showGridlines
            responsiveLayout="scroll"
          >
            <!-- Machine ID Column -->
            <Column field="machine.machine_id" header="Machine ID" sortable>
              <template #body="{ data }">
                <div class="machine-id">
                  <span class="id-text">{{ data.machine.machine_id.substring(0, 8) }}...</span>
                  <Button
                    icon="pi pi-external-link"
                    class="p-button-text p-button-sm"
                    @click="viewMachineDetails(data.machine.machine_id)"
                    v-tooltip.top="'View Details'"
                  />
                </div>
              </template>
            </Column>

            <!-- Hostname Column -->
            <Column field="machine.hostname" header="Hostname" sortable>
              <template #body="{ data }">
                <div class="hostname">
                  <i class="pi pi-desktop"></i>
                  <span>{{ data.machine.hostname }}</span>
                </div>
              </template>
            </Column>

            <!-- OS Column -->
            <Column field="machine.os_name" header="Operating System" sortable>
              <template #body="{ data }">
                <div class="os-info">
                  <Badge :value="data.machine.os_name" severity="info" />
                  <small>{{ data.machine.os_version }}</small>
                </div>
              </template>
            </Column>

            <!-- Last Check-in Column -->
            <Column field="machine.last_updated" header="Last Check-in" sortable>
              <template #body="{ data }">
                <div class="last-checkin">
                  <span>{{ formatRelativeTime(data.machine.last_updated) }}</span>
                  <small>{{ formatDate(data.machine.last_updated) }}</small>
                </div>
              </template>
            </Column>

            <!-- Disk Encryption Column -->
            <Column header="Disk Encrypted" sortable>
              <template #body="{ data }">
                <div 
                  class="status-cell clickable"
                  @click="showHealthDetails(data, 'encrypted')"
                  :class="{ 'has-issue': !data.latest_report?.encrypted }"
                >
                  <i :class="getStatusIcon(data.latest_report?.encrypted)"></i>
                  <span>{{ getStatusText(data.latest_report?.encrypted) }}</span>
                  <i class="pi pi-info-circle info-icon"></i>
                </div>
              </template>
            </Column>

            <!-- OS Updated Column -->
            <Column header="OS Updated" sortable>
              <template #body="{ data }">
                <div 
                  class="status-cell clickable"
                  @click="showHealthDetails(data, 'os_updated')"
                  :class="{ 'has-issue': !data.latest_report?.os_updated }"
                >
                  <i :class="getStatusIcon(data.latest_report?.os_updated)"></i>
                  <span>{{ getStatusText(data.latest_report?.os_updated) }}</span>
                  <i class="pi pi-info-circle info-icon"></i>
                </div>
              </template>
            </Column>

            <!-- Antivirus Column -->
            <Column header="Antivirus" sortable>
              <template #body="{ data }">
                <div 
                  class="status-cell clickable"
                  @click="showHealthDetails(data, 'antivirus_status')"
                  :class="{ 'has-issue': !data.latest_report?.antivirus_status }"
                >
                  <i :class="getStatusIcon(data.latest_report?.antivirus_status)"></i>
                  <span>{{ getStatusText(data.latest_report?.antivirus_status) }}</span>
                  <i class="pi pi-info-circle info-icon"></i>
                </div>
              </template>
            </Column>

            <!-- Sleep Settings Column -->
            <Column header="Sleep Settings" sortable>
              <template #body="{ data }">
                <div 
                  class="status-cell clickable"
                  @click="showHealthDetails(data, 'sleep_settings')"
                  :class="{ 'has-issue': !data.latest_report?.sleep_settings }"
                >
                  <i :class="getStatusIcon(data.latest_report?.sleep_settings)"></i>
                  <span>{{ getStatusText(data.latest_report?.sleep_settings) }}</span>
                  <i class="pi pi-info-circle info-icon"></i>
                </div>
              </template>
            </Column>

            <!-- Overall Status Column -->
            <Column header="Overall Status" sortable>
              <template #body="{ data }">
                <Badge
                  :value="data.has_issues ? 'Issues' : 'Healthy'"
                  :severity="data.has_issues ? 'danger' : 'success'"
                />
              </template>
            </Column>
          </DataTable>
        </div>
      </template>
    </Card>

    <!-- Health Details Modal -->
    <Dialog 
      v-model:visible="healthModalVisible" 
      :header="healthModalTitle" 
      modal 
      class="health-details-modal"
      :style="{ width: '600px' }"
    >
      <div v-if="selectedHealthData" class="health-details-content">
        <div class="machine-info">
          <h3>{{ selectedHealthData.machine.hostname }}</h3>
          <p class="machine-details">
            <strong>OS:</strong> {{ selectedHealthData.machine.os_name }} {{ selectedHealthData.machine.os_version }}<br>
            <strong>Last Check:</strong> {{ formatDate(selectedHealthData.latest_report?.timestamp) }}
          </p>
        </div>

        <div class="health-check-details">
          <div class="check-status">
            <i :class="getStatusIcon(selectedHealthData.latest_report?.[selectedHealthCheckType])" class="status-icon-large"></i>
            <div class="status-info">
              <h4>{{ getHealthCheckTitle(selectedHealthCheckType) }}</h4>
              <p class="status-description">{{ getHealthCheckDescription(selectedHealthCheckType, selectedHealthData.latest_report?.[selectedHealthCheckType]) }}</p>
            </div>
          </div>

          <div class="recommendations">
            <h5>Recommendations:</h5>
            <ul>
              <li v-for="(rec, index) in getHealthCheckRecommendations(selectedHealthCheckType, selectedHealthData.latest_report?.[selectedHealthCheckType])" :key="index">
                {{ rec }}
              </li>
            </ul>
          </div>

          <div class="technical-details">
            <h5>Technical Details:</h5>
            <div class="tech-info">
              <p><strong>Check Type:</strong> {{ getHealthCheckType(selectedHealthCheckType) }}</p>
              <p><strong>Status:</strong> {{ getStatusText(selectedHealthData.latest_report?.[selectedHealthCheckType]) }}</p>
              <p><strong>Last Verified:</strong> {{ formatDate(selectedHealthData.latest_report?.timestamp) }}</p>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <Button label="Close" @click="healthModalVisible = false" class="p-button-text" />
        <Button 
          v-if="selectedHealthData?.latest_report?.[selectedHealthCheckType] === false"
          label="Mark as Reviewed" 
          @click="markAsReviewed" 
          class="p-button-success" 
        />
      </template>
    </Dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useToast } from 'primevue/usetoast'
import { machineAPI, formatDate, formatRelativeTime, getStatusIcon, getStatusText } from '../services/api'

export default {
  name: 'Dashboard',
  setup() {
    const toast = useToast()
    
    // Reactive data
    const machines = ref([])
    const stats = ref({})
    const loading = ref(false)
    const exporting = ref(false)
    const totalCount = ref(0)
    
    // Health Details Modal
    const healthModalVisible = ref(false)
    const selectedHealthData = ref(null)
    const selectedHealthCheckType = ref('')
    
    // Filters
    const filters = ref({
      os: null,
      has_issues: null,
      limit: 10,
      offset: 0
    })
    
    // Options for dropdowns
    const osOptions = ref([
      { label: 'All OS', value: null },
      { label: 'Windows', value: 'windows' },
      { label: 'macOS', value: 'darwin' },
      { label: 'Linux', value: 'linux' }
    ])
    
    const healthOptions = ref([
      { label: 'All Status', value: null },
      { label: 'Healthy', value: false },
      { label: 'With Issues', value: true }
    ])
    
    // Computed properties
    const healthPercentage = computed(() => {
      if (!stats.value.total_machines) return 0
      return Math.round((stats.value.machines_healthy / stats.value.total_machines) * 100)
    })
    
    const healthModalTitle = computed(() => {
      if (!selectedHealthData.value || !selectedHealthCheckType.value) return 'Health Details'
      return `${getHealthCheckTitle(selectedHealthCheckType.value)} - ${selectedHealthData.value.machine.hostname}`
    })
    
    // Methods
    const loadData = async () => {
      loading.value = true
      try {
        const [machinesResponse, statsResponse] = await Promise.all([
          machineAPI.getMachines(filters.value),
          machineAPI.getStats()
        ])
        
        machines.value = machinesResponse.data.machines
        totalCount.value = machinesResponse.data.total_count
        stats.value = statsResponse.data
        
        toast.add({
          severity: 'success',
          summary: 'Success',
          detail: 'Data loaded successfully',
          life: 3000
        })
      } catch (error) {
        console.error('Error loading data:', error)
        toast.add({
          severity: 'error',
          summary: 'Error',
          detail: 'Failed to load data',
          life: 3000
        })
      } finally {
        loading.value = false
      }
    }
    
    const loadStats = async () => {
      try {
        const response = await machineAPI.getStats()
        stats.value = response.data
      } catch (error) {
        console.error('Error loading stats:', error)
      }
    }
    
    const applyFilters = () => {
      filters.value.offset = 0
      loadData()
    }
    
    const onPageChange = (event) => {
      filters.value.offset = event.first
      filters.value.limit = event.rows
      loadData()
    }
    
    const onSort = (event) => {
      // Handle sorting if needed
      console.log('Sort event:', event)
    }
    
    const exportData = async () => {
      exporting.value = true
      try {
        const response = await machineAPI.exportCSV(filters.value)
        
        // Create download link
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `machines_export_${new Date().toISOString().split('T')[0]}.csv`)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
        
        toast.add({
          severity: 'success',
          summary: 'Success',
          detail: 'Data exported successfully',
          life: 3000
        })
      } catch (error) {
        console.error('Error exporting data:', error)
        toast.add({
          severity: 'error',
          summary: 'Error',
          detail: 'Failed to export data',
          life: 3000
        })
      } finally {
        exporting.value = false
      }
    }
    
    const viewMachineDetails = (machineId) => {
      // Navigate to machine details page or show modal
      console.log('View machine details:', machineId)
      toast.add({
        severity: 'info',
        summary: 'Info',
        detail: `Viewing details for machine ${machineId.substring(0, 8)}...`,
        life: 3000
      })
    }
    
    // Health Details Methods
    const showHealthDetails = (machine, checkType) => {
      selectedHealthData.value = machine
      selectedHealthCheckType.value = checkType
      healthModalVisible.value = true
    }
    
    const getHealthCheckTitle = (checkType) => {
      const titles = {
        encrypted: 'Disk Encryption',
        os_updated: 'Operating System Updates',
        antivirus_status: 'Antivirus Protection',
        sleep_settings: 'Sleep Settings'
      }
      return titles[checkType] || 'Health Check'
    }
    
    const getHealthCheckDescription = (checkType, status) => {
      const descriptions = {
        encrypted: {
          true: 'Disk encryption is properly configured and active, providing data protection.',
          false: 'Disk encryption is not enabled or not properly configured, which may pose a security risk.'
        },
        os_updated: {
          true: 'Operating system is up to date with the latest security patches and updates.',
          false: 'Operating system updates are available or pending, which may include important security fixes.'
        },
        antivirus_status: {
          true: 'Antivirus software is active and providing real-time protection.',
          false: 'Antivirus software is not detected or not properly configured, leaving the system vulnerable.'
        },
        sleep_settings: {
          true: 'Sleep settings are properly configured for security and power management.',
          false: 'Sleep settings may not be optimally configured for security or power efficiency.'
        }
      }
      return descriptions[checkType]?.[status] || 'Health check status information.'
    }
    
    const getHealthCheckRecommendations = (checkType, status) => {
      const recommendations = {
        encrypted: {
          true: [
            'Continue monitoring disk encryption status',
            'Ensure encryption keys are properly backed up',
            'Regularly verify encryption is active'
          ],
          false: [
            'Enable BitLocker (Windows) or FileVault (macOS)',
            'For Linux, configure LUKS encryption',
            'Backup encryption keys securely',
            'Test encryption recovery procedures'
          ]
        },
        os_updated: {
          true: [
            'Continue automatic update policies',
            'Monitor for critical security updates',
            'Test updates in staging environment'
          ],
          false: [
            'Install available operating system updates',
            'Enable automatic updates if not already enabled',
            'Schedule regular update maintenance windows',
            'Review and approve pending updates'
          ]
        },
        antivirus_status: {
          true: [
            'Keep antivirus software updated',
            'Regularly scan for malware',
            'Monitor antivirus logs for threats'
          ],
          false: [
            'Install and configure antivirus software',
            'Enable real-time protection features',
            'Update antivirus definitions regularly',
            'Configure scheduled scans'
          ]
        },
        sleep_settings: {
          true: [
            'Continue current sleep configuration',
            'Monitor power consumption',
            'Review settings periodically'
          ],
          false: [
            'Configure appropriate sleep timeouts',
            'Enable password protection on wake',
            'Disable sleep for critical servers',
            'Test sleep/wake functionality'
          ]
        }
      }
      return recommendations[checkType]?.[status] || ['Review system configuration']
    }
    
    const getHealthCheckType = (checkType) => {
      const types = {
        encrypted: 'Security Check',
        os_updated: 'Update Check',
        antivirus_status: 'Protection Check',
        sleep_settings: 'Configuration Check'
      }
      return types[checkType] || 'System Check'
    }
    
    const markAsReviewed = () => {
      // Here you could implement marking issues as reviewed
      toast.add({
        severity: 'success',
        summary: 'Reviewed',
        detail: 'Health issue marked as reviewed',
        life: 3000
      })
      healthModalVisible.value = false
    }
    
    // Event listeners
    const handleRefreshData = () => {
      loadData()
    }
    
    // Lifecycle
    onMounted(() => {
      loadData()
      window.addEventListener('refresh-data', handleRefreshData)
    })
    
    onUnmounted(() => {
      window.removeEventListener('refresh-data', handleRefreshData)
    })
    
    return {
      machines,
      stats,
      loading,
      exporting,
      totalCount,
      filters,
      osOptions,
      healthOptions,
      healthPercentage,
      healthModalVisible,
      selectedHealthData,
      selectedHealthCheckType,
      healthModalTitle,
      loadData,
      applyFilters,
      onPageChange,
      onSort,
      exportData,
      viewMachineDetails,
      showHealthDetails,
      getHealthCheckTitle,
      getHealthCheckDescription,
      getHealthCheckRecommendations,
      getHealthCheckType,
      markAsReviewed,
      formatDate,
      formatRelativeTime,
      getStatusIcon,
      getStatusText
    }
  }
}
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

/* Statistics Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.stat-card {
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-size: 1.5rem;
}

.stat-icon.healthy {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
}

.stat-icon.warning {
  background: linear-gradient(135deg, #ffc107 0%, #fd7e14 100%);
}

.stat-icon.info {
  background: linear-gradient(135deg, #17a2b8 0%, #6f42c1 100%);
}

.stat-info h3 {
  font-size: 2rem;
  font-weight: 700;
  margin: 0;
  color: #495057;
}

.stat-info p {
  margin: 0;
  color: #6c757d;
  font-size: 0.875rem;
}

/* Filters Card */
.filters-card {
  margin-bottom: 1rem;
}

.filters-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.filters-left {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.filter-group label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.filter-dropdown {
  min-width: 150px;
}

.filters-right {
  display: flex;
  gap: 0.5rem;
}

/* Table Card */
.table-card {
  flex: 1;
}

.table-container {
  overflow-x: auto;
}

.machines-table {
  width: 100%;
}

/* Table Column Styles */
.machine-id {
  display: flex;
  align-items: center;
}

/* Clickable Status Cells */
.status-cell.clickable {
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 6px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  position: relative;
}

.status-cell.clickable:hover {
  background-color: #f8f9fa;
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.status-cell.clickable.has-issue {
  background-color: #fff3cd;
  border: 1px solid #ffeaa7;
}

.status-cell.clickable.has-issue:hover {
  background-color: #ffeaa7;
  border-color: #fdcb6e;
}

.info-icon {
  font-size: 0.875rem;
  color: #6c757d;
  margin-left: auto;
  opacity: 0.7;
  transition: opacity 0.2s ease;
}

.status-cell.clickable:hover .info-icon {
  opacity: 1;
  color: #495057;
}

/* Health Details Modal */
.health-details-modal {
  max-width: 600px;
}

.health-details-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.machine-info {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid #007bff;
}

.machine-info h3 {
  margin: 0 0 0.5rem 0;
  color: #495057;
  font-size: 1.25rem;
}

.machine-details {
  margin: 0;
  color: #6c757d;
  font-size: 0.875rem;
  line-height: 1.5;
}

.health-check-details {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.check-status {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fa;
  border-radius: 8px;
}

.status-icon-large {
  font-size: 2rem;
  margin-top: 0.25rem;
}

.status-info h4 {
  margin: 0 0 0.5rem 0;
  color: #495057;
  font-size: 1.1rem;
}

.status-description {
  margin: 0;
  color: #6c757d;
  line-height: 1.5;
}

.recommendations {
  background: #e3f2fd;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid #2196f3;
}

.recommendations h5 {
  margin: 0 0 0.75rem 0;
  color: #1976d2;
  font-size: 1rem;
}

.recommendations ul {
  margin: 0;
  padding-left: 1.25rem;
}

.recommendations li {
  margin-bottom: 0.5rem;
  color: #424242;
  line-height: 1.4;
}

.technical-details {
  background: #f5f5f5;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid #757575;
}

.technical-details h5 {
  margin: 0 0 0.75rem 0;
  color: #424242;
  font-size: 1rem;
}

.tech-info p {
  margin: 0 0 0.5rem 0;
  color: #616161;
  font-size: 0.875rem;
}

.tech-info p:last-child {
  margin-bottom: 0;
}

.id-text {
  font-family: 'Courier New', monospace;
  font-size: 0.875rem;
}

.hostname {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.hostname i {
  color: #6c757d;
}

.os-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.os-info small {
  color: #6c757d;
  font-size: 0.75rem;
}

.last-checkin {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.last-checkin small {
  color: #6c757d;
  font-size: 0.75rem;
}

.status-cell {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.status-cell i {
  font-size: 1.1rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  }
  
  .filters-content {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filters-left {
    flex-direction: column;
  }
  
  .filters-right {
    justify-content: center;
  }
  
  .stat-content {
    flex-direction: column;
    text-align: center;
  }
  
  .stat-icon {
    width: 50px;
    height: 50px;
    font-size: 1.25rem;
  }
  
  .stat-info h3 {
    font-size: 1.5rem;
  }
}
</style>
