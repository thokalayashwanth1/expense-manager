<script setup>
import { computed, ref, watch } from "vue";
import { Avatar, Button, TabButtons, createResource } from "frappe-ui";
import { BarChart } from "frappe-ui/charts";
import BudgetBar from "../components/BudgetBar.vue";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
import StatCard from "../components/StatCard.vue";
import { formatMoney, totalsBy } from "../format";

const period = ref("month");
const periodOptions = [
  { label: "This week", value: "week" },
  { label: "This month", value: "month" },
];

const report = createResource({
  url: "expense_manager.api.get_expense_report",
  params: { period: period.value },
  auto: true,
});
const trend = createResource({ url: "expense_manager.api.get_monthly_trend", auto: true });
const budgets = createResource({ url: "expense_manager.api.get_budget_status", auto: true });

watch(period, (value) => report.submit({ period: value }));

const rows = computed(() => report.data || []);
const grandTotal = computed(() => rows.value.reduce((sum, row) => sum + row.total, 0));
const byCategory = computed(() => totalsBy(rows.value, "category"));
const byPerson = computed(() =>
  totalsBy(rows.value, "spent_by").map((person) => ({
    ...person,
    share: grandTotal.value ? Math.round((person.total / grandTotal.value) * 100) : 0,
  })),
);

const cards = computed(() => [
  {
    label: "Total spent",
    value: formatMoney(grandTotal.value),
    icon: "lucide-wallet",
    hint: period.value === "week" ? "this week" : "this month",
  },
  { label: "Categories used", value: byCategory.value.length, icon: "lucide-tags", hint: "with spending" },
  {
    label: "Top category",
    value: byCategory.value[0]?.label ?? "None",
    icon: "lucide-trophy",
    hint: byCategory.value[0] ? formatMoney(byCategory.value[0].total) : "",
  },
  {
    label: "Top spender",
    value: byPerson.value[0]?.label.split("@")[0] ?? "None",
    icon: "lucide-user",
    hint: byPerson.value[0] ? formatMoney(byPerson.value[0].total) : "",
  },
]);

const downloadCsv = () => {
  const lines = ["person,category,total", ...rows.value.map((row) => `${row.spent_by},${row.category},${row.total}`)];
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n")], { type: "text/csv" }));
  link.download = `expense-report-${period.value}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
};
</script>

<template>
  <PageTitle title="Reports">
    <template #actions>
      <TabButtons v-model="period" :options="periodOptions" />
      <Button variant="outline" icon-left="lucide-download" label="CSV" :disabled="!rows.length" @click="downloadCsv" />
    </template>
  </PageTitle>

  <div class="mx-auto w-full max-w-[1100px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <StatCard v-for="card in cards" :key="card.label" v-bind="card" />
    </div>

    <div class="h-80 rounded-6 border bg-surface-elevation-1 p-4">
      <BarChart
        title="Spending trend"
        subtitle="Last 6 months"
        :data="trend.data || []"
        x="month"
        y="total"
        :y-axis="{ format: formatMoney }"
        :loading="trend.loading"
      />
    </div>

    <div class="grid gap-3 lg:grid-cols-2">
      <div class="h-80 rounded-6 border bg-surface-elevation-1 p-4">
        <BarChart
          title="By category"
          :data="byCategory"
          x="label"
          y="total"
          horizontal
          :y-axis="{ format: formatMoney }"
          :loading="report.loading"
        />
      </div>

      <SectionCard title="By person" :empty-text="!byPerson.length ? 'No expenses in this period.' : ''">
        <ul class="space-y-3">
          <li v-for="person in byPerson" :key="person.label" class="flex items-center gap-3">
            <Avatar :label="person.label" size="lg" />
            <div class="min-w-0 flex-1">
              <div class="flex justify-between text-sm text-ink-gray-8">
                <span class="truncate">{{ person.label }}</span>
                <span class="font-medium">{{ formatMoney(person.total) }}</span>
              </div>
              <div class="mt-1 flex items-center gap-2">
                <div class="h-1.5 flex-1 rounded bg-surface-gray-2">
                  <div class="h-1.5 rounded bg-surface-gray-7" :style="{ width: `${person.share}%` }" />
                </div>
                <span class="w-9 text-right text-xs text-ink-gray-5">{{ person.share }}%</span>
              </div>
            </div>
          </li>
        </ul>
      </SectionCard>
    </div>

    <SectionCard
      title="Budget utilisation this month"
      :empty-text="budgets.data && !budgets.data.length ? 'No budgets set.' : ''"
    >
      <ul class="space-y-5">
        <li v-for="budget in budgets.data" :key="budget.name"><BudgetBar :budget="budget" /></li>
      </ul>
    </SectionCard>
  </div>
</template>
