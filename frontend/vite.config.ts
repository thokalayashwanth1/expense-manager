import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import frappeui from 'frappe-ui/vite'

export default defineConfig({
  plugins: [frappeui({ frontendRoute: '/expense_manager' }), vue()],
  optimizeDeps: {
    exclude: ['frappe-ui', 'frappe-ui/charts', 'frappe-ui/list'],
  },
})
