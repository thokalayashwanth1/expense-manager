<script setup lang="ts">
import { FrappeUIProvider, createResource } from 'frappe-ui'
import AppLayout from './components/AppLayout.vue'

const profile = createResource({ url: 'expense_manager.api.get_profile', auto: true })
</script>

<template>
  <FrappeUIProvider>
    <div class="h-screen bg-surface-base text-ink-gray-8">
      <AppLayout v-if="profile.data && !profile.data.dependent" :profile="profile.data" />
      <p v-else-if="profile.data" class="p-6 text-ink-gray-6">
        The dependent portal is still on the previous version of this app.
      </p>
    </div>
  </FrappeUIProvider>
</template>
