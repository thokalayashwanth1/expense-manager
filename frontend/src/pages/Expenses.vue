<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { Badge, Button, FormControl, createListResource } from "frappe-ui";
import { List, ListCell, ListRow } from "frappe-ui/list";
import PageTitle from "../components/PageTitle.vue";
import QuickAddExpense from "../components/QuickAddExpense.vue";
import { formatMoney } from "../format";

const showAdd = ref(false);
const categoryFilter = ref("");

const expenses = createListResource({
  doctype: "Expense",
  fields: ["name", "amount", "category", "description", "spent_by", "source", "creation"],
  orderBy: "creation desc",
  pageLength: 50,
  auto: true,
});

let timer;
onMounted(() => (timer = setInterval(() => expenses.reload(), 10000)));
onUnmounted(() => clearInterval(timer));

const filterOptions = computed(() => {
  const names = [...new Set((expenses.data || []).map((expense) => expense.category))].sort();
  return [{ label: "All categories", value: "" }, ...names.map((name) => ({ label: name, value: name }))];
});
const visible = computed(() =>
  (expenses.data || []).filter((expense) => !categoryFilter.value || expense.category === categoryFilter.value),
);
const visibleTotal = computed(() => visible.value.reduce((sum, expense) => sum + expense.amount, 0));
</script>

<template>
  <PageTitle title="Expenses">
    <template #actions>
      <FormControl v-model="categoryFilter" type="select" :options="filterOptions" />
      <Button variant="solid" icon-left="lucide-plus" label="Add expense" @click="showAdd = true" />
    </template>
  </PageTitle>

  <div class="mx-auto w-full max-w-[940px] px-3 pb-10 pt-5 sm:px-5">
    <p class="mb-2 text-sm text-ink-gray-5">
      {{ visible.length }} shown · {{ formatMoney(visibleTotal) }} · refreshes every 10 seconds
    </p>
    <p v-if="expenses.data && !visible.length" class="py-6 text-sm text-ink-gray-5">No expenses found.</p>
    <List class="-mx-3" :columns="['minmax(0,1fr)', 'auto', 'auto']" :row-height="60">
      <ListRow v-for="expense in visible" :key="expense.name">
        <ListCell>
          <div class="min-w-0 flex-1">
            <div class="truncate text-base text-ink-gray-8">{{ expense.description || expense.category }}</div>
            <div class="mt-1 truncate text-sm text-ink-gray-5">
              {{ expense.category }} · {{ expense.spent_by }} · {{ expense.creation.slice(0, 16) }}
            </div>
          </div>
        </ListCell>
        <ListCell>
          <Badge :theme="expense.source === 'Telegram' ? 'blue' : 'gray'" :label="expense.source" />
        </ListCell>
        <ListCell class="justify-end">
          <span class="text-base font-medium text-ink-gray-8">{{ formatMoney(expense.amount) }}</span>
        </ListCell>
      </ListRow>
    </List>
  </div>

  <QuickAddExpense v-model="showAdd" @added="expenses.reload()" />
</template>
