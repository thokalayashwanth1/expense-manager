<script setup>
import { barClass } from "../format";

defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], required: true },
  hint: { type: String, default: "" },
  icon: { type: String, default: "" },
  alert: { type: Boolean, default: false },
  percent: { type: Number, default: undefined },
});
</script>

<template>
  <div class="rounded-6 border bg-surface-elevation-1 p-4">
    <div class="flex items-start justify-between">
      <p class="text-xs font-medium uppercase tracking-wide text-ink-gray-5">{{ label }}</p>
      <span v-if="icon" class="grid size-8 place-content-center rounded-6 bg-surface-gray-2">
        <span :class="[icon, alert ? 'text-ink-red-5' : 'text-ink-gray-6']" class="size-4" aria-hidden="true" />
      </span>
    </div>
    <p class="mt-2 truncate text-2xl font-semibold" :class="alert ? 'text-ink-red-5' : 'text-ink-gray-9'">{{ value }}</p>
    <div v-if="percent !== undefined" class="mt-2 h-1.5 rounded bg-surface-gray-2">
      <div class="h-1.5 rounded" :class="barClass(percent)" :style="{ width: `${Math.min(percent, 100)}%` }" />
    </div>
    <p v-if="hint" class="mt-2 text-xs text-ink-gray-5">{{ hint }}</p>
  </div>
</template>
