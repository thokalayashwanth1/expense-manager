<script setup>
import { computed, ref } from "vue";
import { Button, FormControl, createResource } from "frappe-ui";
import { createAction } from "../api";
import BudgetBar from "../components/BudgetBar.vue";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
import KpiStrip from "../components/KpiStrip.vue";
import { formatMoney } from "../format";

const category = ref("");
const amount = ref("");

const categories = createResource({ url: "expense_manager.api.get_allowed_categories", auto: true });
const status = createResource({ url: "expense_manager.api.get_budget_status", auto: true });

const saveBudget = createAction({
  success: "Budget saved",
  url: "expense_manager.api.set_budget",
  onSuccess: () => {
    amount.value = "";
    status.reload();
  },
});

const categoryOptions = computed(() =>
  (categories.data || []).map((name) => ({ label: name, value: name })),
);
const sumOf = (key) => (status.data || []).reduce((sum, budget) => sum + budget[key], 0);
const usedPercent = computed(() =>
  sumOf("amount") ? Math.round((sumOf("spent") / sumOf("amount")) * 100) : 0,
);
const cards = computed(() => [
  { label: "Budgeted", value: formatMoney(sumOf("amount")), hint: "this month", icon: "lucide-wallet" },
  { label: "Spent", value: formatMoney(sumOf("spent")), hint: "you and your dependents", icon: "lucide-receipt" },
  {
    label: "Remaining",
    value: formatMoney(sumOf("amount") - sumOf("spent")),
    hint: `${usedPercent.value}% of budget used`,
    icon: "lucide-piggy-bank",
    percent: usedPercent.value,
  },
]);
const submitBudget = () => saveBudget.submit({ category: category.value, amount: amount.value });
</script>

<template>
  <PageTitle title="Budgets" />

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <KpiStrip :cards="cards" />

    <SectionCard title="Set a budget for this month">
      <div class="grid gap-3 md:grid-cols-3">
        <FormControl v-model="category" type="select" :options="categoryOptions" placeholder="Category" />
        <FormControl v-model="amount" type="number" placeholder="Amount" />
        <Button
          variant="solid"
          label="Save budget"
          :disabled="!category || !amount"
          :loading="saveBudget.loading"
          @click="submitBudget"
        />
      </div>
    </SectionCard>

    <SectionCard
      title="This month"
      :loading="status.loading && !status.data"
      :empty-text="status.data && !status.data.length ? 'No budgets set for this month.' : ''"
    >
      <ul class="space-y-5">
        <li v-for="budget in status.data" :key="budget.name"><BudgetBar :budget="budget" /></li>
      </ul>
    </SectionCard>
  </div>
</template>
