<script setup>
defineProps({
  title: { type: String, default: "" },
  loading: { type: Boolean, default: false },
  emptyText: { type: String, default: "" },
});
</script>

<template>
  <section class="rounded-6 border bg-surface-elevation-1 p-4">
    <h2 v-if="title" class="mb-3 text-base font-semibold text-ink-gray-8">{{ title }}</h2>
    <p v-if="loading" class="text-sm text-ink-gray-5">Loading…</p>
    <p v-else-if="emptyText" class="text-sm text-ink-gray-5">{{ emptyText }}</p>
    <slot v-else />
  </section>
</template>
