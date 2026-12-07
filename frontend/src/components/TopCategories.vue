<script setup>
import { computed } from "vue";
import { categoryIcon } from "../categoryIcons";
import { formatMoney } from "../format";

const props = defineProps({
  items: { type: Array, required: true },
  total: { type: Number, required: true },
  limit: { type: Number, default: 6 },
});

const rows = computed(() =>
  props.items.slice(0, props.limit).map((item) => ({
    ...item,
    share: props.total ? Math.round((item.total / props.total) * 100) : 0,
    width: (item.total / props.items[0].total) * 100,
  })),
);
</script>

<template>
  <section class="h-80 overflow-hidden rounded-6 border bg-surface-elevation-1 p-4">
    <h2 class="mb-3 text-base font-semibold text-ink-gray-8">Top categories</h2>
    <p v-if="!rows.length" class="text-sm text-ink-gray-5">No expenses in this period.</p>
    <ul class="h-60 space-y-3 overflow-y-auto pr-1">
      <li v-for="item in rows" :key="item.label" class="flex items-center gap-3">
        <span class="grid size-9 shrink-0 place-content-center rounded-6 bg-surface-gray-2">
          <span :class="categoryIcon(item.label)" class="size-4 text-ink-gray-6" aria-hidden="true" />
        </span>
        <div class="min-w-0 flex-1">
          <div class="flex justify-between text-sm text-ink-gray-8">
            <span class="truncate">{{ item.label }}</span>
            <span class="font-medium">{{ formatMoney(item.total) }}</span>
          </div>
          <div class="mt-1 flex items-center gap-2">
            <div class="h-1.5 flex-1 rounded bg-surface-gray-2">
              <div class="h-1.5 rounded bg-surface-gray-7" :style="{ width: `${item.width}%` }" />
            </div>
            <span class="w-9 text-right text-xs text-ink-gray-5">{{ item.share }}%</span>
          </div>
        </div>
      </li>
    </ul>
  </section>
</template>
