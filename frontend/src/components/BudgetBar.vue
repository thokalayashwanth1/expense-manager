<script setup>
import { computed } from "vue";
import { formatMoney, percentUsed } from "../format";

const props = defineProps({ budget: { type: Object, required: true } });
const over = computed(() => props.budget.spent > props.budget.amount);
</script>

<template>
  <div>
    <div class="flex justify-between text-sm text-ink-gray-8">
      <span>{{ budget.category }}</span>
      <span :class="over ? 'font-medium text-ink-red-5' : ''">
        {{ Math.round((budget.spent / budget.amount) * 100) }}% ·
        {{ formatMoney(budget.spent) }} of {{ formatMoney(budget.amount) }}
      </span>
    </div>
    <div class="mt-1 h-2 rounded bg-surface-gray-2">
      <div
        class="h-2 rounded"
        :class="over ? 'bg-surface-red-7' : 'bg-surface-gray-7'"
        :style="{ width: `${percentUsed(budget)}%` }"
      />
    </div>
  </div>
</template>
