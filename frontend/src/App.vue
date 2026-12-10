<script setup lang="ts">
import { computed, provide } from 'vue'
import { FrappeUIProvider, createResource } from 'frappe-ui'
import AppLayout from './components/AppLayout.vue'
import PortalShell from './components/PortalShell.vue'
import Portal from './pages/Portal.vue'

const profile = createResource({ url: 'expense_manager.api.get_profile', auto: true })
provide('isAdmin', computed(() => Boolean(profile.data?.is_admin)))
</script>

<template>
  <FrappeUIProvider>
    <div class="h-screen bg-surface-base text-ink-gray-8">
      <template v-if="profile.data">
        <PortalShell
          v-if="profile.data.dependent"
          :profile="profile.data"
        >
          <Portal :profile="profile.data" />
        </PortalShell>
        <AppLayout v-else :profile="profile.data" />
      </template>
    </div>
  </FrappeUIProvider>
</template>
