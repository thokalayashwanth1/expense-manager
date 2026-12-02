<script setup>
import { computed, ref, watch } from "vue";
import { Button, TabButtons, createResource } from "frappe-ui";
import { BarChart } from "frappe-ui/charts";
import BudgetBar from "../components/BudgetBar.vue";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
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
const byPerson = computed(() => totalsBy(rows.value, "spent_by"));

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

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <p class="text-sm text-ink-gray-5">
      {{ formatMoney(grandTotal) }} spent {{ period === "week" ? "this week" : "this month" }}
    </p>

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

    <div class="grid gap-3 md:grid-cols-2">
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
        <ul class="divide-y">
          <li v-for="person in byPerson" :key="person.label" class="flex justify-between py-2 text-sm text-ink-gray-8">
            <span>{{ person.label }}</span>
            <span class="font-medium">{{ formatMoney(person.total) }}</span>
          </li>
        </ul>
      </SectionCard>
    </div>

    <SectionCard
      title="Budget utilisation this month"
      :empty-text="budgets.data && !budgets.data.length ? 'No budgets set.' : ''"
    >
      <ul class="space-y-4">
        <li v-for="budget in budgets.data" :key="budget.name"><BudgetBar :budget="budget" /></li>
      </ul>
    </SectionCard>
  </div>
</template>
