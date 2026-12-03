<script setup>
import { computed, ref, watch } from "vue";
import { Avatar, Button, TabButtons, createListResource, createResource } from "frappe-ui";
import { BarChart, DonutChart } from "frappe-ui/charts";
import { List, ListCell, ListRow } from "frappe-ui/list";
import { categoryIcon } from "../categoryIcons";
import PageTitle from "../components/PageTitle.vue";
import QuickAddExpense from "../components/QuickAddExpense.vue";
import { formatMoney, totalsBy } from "../format";

const period = ref("month");
const showQuickAdd = ref(false);
const periodOptions = [
  { label: "This week", value: "week" },
  { label: "This month", value: "month" },
];

const profile = createResource({ url: "expense_manager.api.get_profile", auto: true });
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

const greeting = computed(() => {
  const hour = new Date().getHours();
  return hour < 12 ? "Good morning" : hour < 17 ? "Good afternoon" : "Good evening";
});
const today = new Date().toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long" });

const sumOf = (items, key) => (items || []).reduce((sum, item) => sum + item[key], 0);
const rows = computed(() => report.data || []);
const totalSpent = computed(() => sumOf(rows.value, "total"));
const budgetTotal = computed(() => sumOf(budgets.data, "amount"));
const budgetSpent = computed(() => sumOf(budgets.data, "spent"));
const budgetPercent = computed(() =>
  budgetTotal.value ? Math.round((budgetSpent.value / budgetTotal.value) * 100) : 0,
);
const overspent = computed(() => (budgets.data || []).filter((budget) => budget.spent > budget.amount));
const byCategory = computed(() => totalsBy(rows.value, "category"));
const byPerson = computed(() => totalsBy(rows.value, "spent_by"));

const topCategories = computed(() =>
  byCategory.value.slice(0, 6).map((item) => ({
    ...item,
    share: totalSpent.value ? Math.round((item.total / totalSpent.value) * 100) : 0,
    width: (item.total / byCategory.value[0].total) * 100,
  })),
);

const budgetRows = computed(() =>
  (budgets.data || [])
    .map((budget) => ({
      ...budget,
      percent: budget.amount ? Math.round((budget.spent / budget.amount) * 100) : 0,
      left: budget.amount - budget.spent,
    }))
    .sort((a, b) => b.percent - a.percent)
    .slice(0, 6),
);

const barClass = (percent) =>
  percent > 100 ? "bg-surface-red-7" : percent >= 80 ? "bg-surface-amber-7" : "bg-surface-green-7";

const cards = computed(() => [
  {
    label: "Total spent",
    value: formatMoney(totalSpent.value),
    hint: period.value === "week" ? "this week" : "this month",
    icon: "lucide-wallet",
  },
  {
    label: "Remaining budget",
    value: formatMoney(budgetTotal.value - budgetSpent.value),
    hint: `${budgetPercent.value}% of ${formatMoney(budgetTotal.value)} used`,
    icon: "lucide-target",
    percent: budgetPercent.value,
  },
  {
    label: "Over budget",
    value: overspent.value.length,
    hint: `of ${(budgets.data || []).length} budgets`,
    icon: overspent.value.length ? "lucide-triangle-alert" : "lucide-circle-check",
    alert: overspent.value.length > 0,
  },
  {
    label: "Dependents",
    value: (dependents.data || []).length,
    hint: "on your plan",
    icon: "lucide-users",
  },
]);
</script>

<template>
  <PageTitle title="Dashboard">
    <template #actions>
      <TabButtons v-model="period" :options="periodOptions" />
      <Button variant="solid" icon-left="lucide-plus" label="New expense" @click="showQuickAdd = true" />
    </template>
  </PageTitle>

  <div class="mx-auto w-full max-w-[1100px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <div>
      <h1 class="text-xl font-semibold text-ink-gray-9">{{ greeting }}, {{ profile.data?.full_name }}</h1>
      <p class="mt-1 text-sm text-ink-gray-5">{{ today }} · here's where your money went</p>
    </div>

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
      <div v-for="card in cards" :key="card.label" class="rounded-6 border bg-surface-elevation-1 p-4">
        <div class="flex items-start justify-between">
          <p class="text-xs font-medium uppercase tracking-wide text-ink-gray-5">{{ card.label }}</p>
          <span class="grid size-8 place-content-center rounded-6 bg-surface-gray-2">
            <span :class="[card.icon, card.alert ? 'text-ink-red-5' : 'text-ink-gray-6']" class="size-4" aria-hidden="true" />
          </span>
        </div>
        <p class="mt-2 text-2xl font-semibold" :class="card.alert ? 'text-ink-red-5' : 'text-ink-gray-9'">
          {{ card.value }}
        </p>
        <div v-if="card.percent !== undefined" class="mt-2 h-1.5 rounded bg-surface-gray-2">
          <div class="h-1.5 rounded" :class="barClass(card.percent)" :style="{ width: `${Math.min(card.percent, 100)}%` }" />
        </div>
        <p class="mt-2 text-xs text-ink-gray-5">{{ card.hint }}</p>
      </div>
    </div>

    <div class="grid gap-3 lg:grid-cols-2">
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

      <section class="h-80 overflow-hidden rounded-6 border bg-surface-elevation-1 p-4">
        <h2 class="mb-3 text-base font-semibold text-ink-gray-8">Top categories</h2>
        <p v-if="!topCategories.length" class="text-sm text-ink-gray-5">No expenses in this period.</p>
        <ul class="h-60 space-y-3 overflow-y-auto pr-1">
          <li v-for="item in topCategories" :key="item.label" class="flex items-center gap-3">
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
    </div>

    <div class="grid gap-3 lg:grid-cols-2">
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

      <section class="h-80 overflow-hidden rounded-6 border bg-surface-elevation-1 p-4">
        <div class="mb-3 flex items-center justify-between">
          <h2 class="text-base font-semibold text-ink-gray-8">Budgets this month</h2>
          <router-link to="/budgets" class="text-sm text-ink-gray-6 hover:text-ink-gray-9">Manage</router-link>
        </div>
        <p v-if="budgets.data && !budgetRows.length" class="text-sm text-ink-gray-5">No budgets set yet.</p>
        <ul class="h-60 space-y-4 overflow-y-auto pr-1">
          <li v-for="budget in budgetRows" :key="budget.name" class="flex items-start gap-3">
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
                <div class="h-1.5 rounded" :class="barClass(budget.percent)" :style="{ width: `${Math.min(budget.percent, 100)}%` }" />
              </div>
              <p class="mt-1 text-xs" :class="budget.left < 0 ? 'text-ink-red-5' : 'text-ink-gray-5'">
                {{ budget.percent }}% used ·
                {{ budget.left < 0 ? `${formatMoney(-budget.left)} over` : `${formatMoney(budget.left)} left` }}
              </p>
            </div>
          </li>
        </ul>
      </section>
    </div>

    <section>
      <div class="mb-2 flex items-center justify-between">
        <h2 class="text-base font-semibold text-ink-gray-8">Pocket money this month</h2>
        <router-link to="/dependents" class="text-sm text-ink-gray-6 hover:text-ink-gray-9">Manage</router-link>
      </div>
      <p v-if="dependents.data && !dependents.data.length" class="text-sm text-ink-gray-5">No dependents yet.</p>
      <div class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="dependent in dependents.data"
          :key="dependent.name"
          class="flex items-center gap-3 rounded-6 border bg-surface-elevation-1 p-3"
        >
          <Avatar :label="dependent.dependent_name" size="lg" />
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-medium text-ink-gray-8">{{ dependent.dependent_name }}</p>
            <p class="text-xs text-ink-gray-5">{{ formatMoney(dependent.allocated) }} allocated</p>
          </div>
          <div class="text-right">
            <p class="text-base font-semibold" :class="dependent.balance < 0 ? 'text-ink-red-5' : 'text-ink-gray-9'">
              {{ formatMoney(dependent.balance) }}
            </p>
            <p class="text-xs text-ink-gray-5">{{ dependent.balance < 0 ? "overspent" : "left" }}</p>
          </div>
        </div>
      </div>
    </section>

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
