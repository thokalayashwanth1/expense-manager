<script setup>
import { computed, ref, watch } from "vue";
import { Button, TabButtons, createListResource, createResource } from "frappe-ui";
import { BarChart, DonutChart } from "frappe-ui/charts";
import { List, ListCell, ListRow } from "frappe-ui/list";
import PageTitle from "../components/PageTitle.vue";
import QuickAddExpense from "../components/QuickAddExpense.vue";
import { formatMoney, totalsBy } from "../format";

const period = ref("month");
const showQuickAdd = ref(false);
const periodOptions = [
  { label: "This week", value: "week" },
  { label: "This month", value: "month" },
];

const report = createResource({
  url: "expense_manager.api.get_expense_report",
  params: { period: period.value },
  auto: true,
});
const budgets = createResource({ url: "expense_manager.api.get_budget_status", auto: true });
const dependents = createResource({ url: "expense_manager.api.get_dependents", auto: true });
const recent = createListResource({
  doctype: "Expense",
  fields: ["name", "amount", "category", "description", "spent_by", "expense_date"],
  orderBy: "creation desc",
  pageLength: 5,
  auto: true,
});

watch(period, (value) => report.submit({ period: value }));

const refreshAll = () => {
  report.reload();
  budgets.reload();
  dependents.reload();
  recent.reload();
};

const rows = computed(() => report.data || []);
const sumOf = (items, key) => (items || []).reduce((sum, item) => sum + item[key], 0);
const budgetTotal = computed(() => sumOf(budgets.data, "amount"));
const budgetSpent = computed(() => sumOf(budgets.data, "spent"));
const overspent = computed(() => (budgets.data || []).filter((budget) => budget.spent > budget.amount));
const byCategory = computed(() => totalsBy(rows.value, "category"));
const byPerson = computed(() => totalsBy(rows.value, "spent_by"));

const cards = computed(() => [
  { label: "Total spent", value: formatMoney(sumOf(rows.value, "total")), alert: false },
  { label: "Remaining budget", value: formatMoney(budgetTotal.value - budgetSpent.value), alert: false },
  { label: "Over budget", value: overspent.value.length, alert: overspent.value.length > 0 },
  { label: "Dependents", value: (dependents.data || []).length, alert: false },
]);
</script>

<template>
  <PageTitle title="Dashboard">
    <template #actions>
      <TabButtons v-model="period" :options="periodOptions" />
      <Button variant="solid" icon-left="lucide-plus" label="Quick add" @click="showQuickAdd = true" />
    </template>
  </PageTitle>

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <div
      v-for="budget in overspent"
      :key="budget.name"
      role="alert"
      class="flex items-center gap-2 rounded-6 border p-3 text-sm text-ink-gray-8"
    >
      <span class="lucide-triangle-alert size-4 shrink-0 text-ink-red-5" aria-hidden="true" />
      <span>
        <strong>Over budget:</strong> {{ budget.category }} is at {{ formatMoney(budget.spent) }} of
        {{ formatMoney(budget.amount) }}.
      </span>
    </div>

    <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <div v-for="card in cards" :key="card.label" class="rounded-6 border bg-surface-elevation-1 p-3">
        <p class="text-sm text-ink-gray-5">{{ card.label }}</p>
        <p class="mt-1 text-xl font-semibold" :class="card.alert ? 'text-ink-red-5' : 'text-ink-gray-9'">
          {{ card.value }}
        </p>
      </div>
    </div>

    <div class="grid gap-3 md:grid-cols-2">
      <div class="h-80 rounded-6 border bg-surface-elevation-1 p-4">
        <DonutChart
          title="By category"
          :data="byCategory"
          category="label"
          value="total"
          :max-slices="7"
          :format="formatMoney"
          :loading="report.loading"
        />
      </div>
      <div class="h-80 rounded-6 border bg-surface-elevation-1 p-4">
        <BarChart
          title="By person"
          :data="byPerson"
          x="label"
          y="total"
          horizontal
          :y-axis="{ format: formatMoney }"
          :loading="report.loading"
        />
      </div>
    </div>

    <section class="rounded-6 border bg-surface-elevation-1 p-4">
      <h2 class="mb-1 text-base font-semibold text-ink-gray-8">Recent expenses</h2>
      <p v-if="recent.data && !recent.data.length" class="py-4 text-sm text-ink-gray-5">No expenses yet.</p>
      <List class="-mx-3" :columns="['minmax(0,1fr)', 'auto']" :row-height="56">
        <ListRow v-for="expense in recent.data" :key="expense.name">
          <ListCell>
            <div class="min-w-0 flex-1">
              <div class="truncate text-base text-ink-gray-8">{{ expense.description || expense.category }}</div>
              <div class="mt-1 truncate text-sm text-ink-gray-5">
                {{ expense.category }} · {{ expense.spent_by }} · {{ expense.expense_date }}
              </div>
            </div>
          </ListCell>
          <ListCell class="justify-end">
            <span class="text-base font-medium text-ink-gray-8">{{ formatMoney(expense.amount) }}</span>
          </ListCell>
        </ListRow>
      </List>
    </section>
  </div>

  <QuickAddExpense v-model="showQuickAdd" @added="refreshAll" />
</template>
