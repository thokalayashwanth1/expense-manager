<script setup>
import { barClass } from "../format";

defineProps({ cards: { type: Array, required: true } });
</script>

<template>
  <div
    class="grid grid-cols-2 gap-4 lg:grid-cols-[repeat(var(--cols),minmax(0,1fr))] lg:gap-0 lg:divide-x lg:divide-outline-gray-2"
    :style="{ '--cols': cards.length }"
  >
    <div v-for="card in cards" :key="card.label" class="lg:px-4 lg:first:pl-0 lg:last:pr-0">
      <p class="text-xs text-ink-gray-5">{{ card.label }}</p>
      <p class="mt-1 truncate text-2xl font-semibold" :class="card.alert ? 'text-ink-red-5' : 'text-ink-gray-9'">
        {{ card.value }}
      </p>
      <div v-if="card.percent !== undefined" class="mt-2 h-1 rounded-full bg-surface-gray-2">
        <div
          class="h-1 rounded-full"
          :class="barClass(card.percent)"
          :style="{ width: `${Math.min(card.percent, 100)}%` }"
        />
      </div>
      <p v-if="card.hint" class="mt-1 flex items-center gap-1 text-xs text-ink-gray-5">
        <span v-if="card.icon" :class="card.icon" class="size-3" aria-hidden="true" />
        {{ card.hint }}
      </p>
    </div>
  </div>
</template>
