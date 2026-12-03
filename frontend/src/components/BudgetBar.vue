<script setup>
import { computed } from "vue";
import { categoryIcon } from "../categoryIcons";
import { barClass, formatMoney } from "../format";

const props = defineProps({ budget: { type: Object, required: true } });

const percent = computed(() =>
  props.budget.amount ? Math.round((props.budget.spent / props.budget.amount) * 100) : 0,
);
const left = computed(() => props.budget.amount - props.budget.spent);
</script>

<template>
  <div class="flex items-start gap-3">
    <span class="grid size-9 shrink-0 place-content-center rounded-6 bg-surface-gray-2">
      <span :class="categoryIcon(budget.category)" class="size-4 text-ink-gray-6" aria-hidden="true" />
    </span>
    <div class="min-w-0 flex-1">
      <div class="flex justify-between text-sm text-ink-gray-8">
        <span class="truncate">{{ budget.category }}</span>
        <span class="text-xs text-ink-gray-5">
          {{ formatMoney(budget.spent) }} of {{ formatMoney(budget.amount) }}
        </span>
      </div>
      <div class="mt-1 h-1.5 rounded bg-surface-gray-2">
        <div class="h-1.5 rounded" :class="barClass(percent)" :style="{ width: `${Math.min(percent, 100)}%` }" />
      </div>
      <p class="mt-1 text-xs" :class="left < 0 ? 'text-ink-red-5' : 'text-ink-gray-5'">
        {{ percent }}% used · {{ left < 0 ? `${formatMoney(-left)} over` : `${formatMoney(left)} left` }}
      </p>
    </div>
  </div>
</template>
