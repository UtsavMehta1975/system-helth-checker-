import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// PrimeVue imports
import PrimeVue from 'primevue/config'
import 'primevue/resources/themes/lara-light-blue/theme.css'
import 'primevue/resources/primevue.min.css'
import 'primeicons/primeicons.css'

// PrimeVue components
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Button from 'primevue/button'
import Card from 'primevue/card'
import ProgressBar from 'primevue/progressbar'
import Badge from 'primevue/badge'
import Dropdown from 'primevue/dropdown'
import InputText from 'primevue/inputtext'
import Toast from 'primevue/toast'
import ToastService from 'primevue/toastservice'
import ConfirmDialog from 'primevue/confirmdialog'
import ConfirmationService from 'primevue/confirmationservice'
import Dialog from 'primevue/dialog'
import Tooltip from 'primevue/tooltip'

const app = createApp(App)

// Use PrimeVue
app.use(PrimeVue, {
  ripple: true,
  inputStyle: 'outlined'
})

// Register global directives
app.directive('tooltip', Tooltip)

// Use services
app.use(ToastService)
app.use(ConfirmationService)

// Use router
app.use(router)

// Register PrimeVue components
app.component('DataTable', DataTable)
app.component('Column', Column)
app.component('Button', Button)
app.component('Card', Card)
app.component('ProgressBar', ProgressBar)
app.component('Badge', Badge)
app.component('Dropdown', Dropdown)
app.component('InputText', InputText)
app.component('Toast', Toast)
app.component('ConfirmDialog', ConfirmDialog)
app.component('Dialog', Dialog)

app.mount('#app')
