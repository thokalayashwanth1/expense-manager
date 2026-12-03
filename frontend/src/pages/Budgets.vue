<script setup>
import { computed, ref } from "vue";
import { Button, FormControl, createResource } from "frappe-ui";
import { createAction } from "../api";
import BudgetBar from "../components/BudgetBar.vue";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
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
const summary = computed(() => [
  { label: "Budgeted", value: formatMoney(sumOf("amount")), icon: "lucide-wallet" },
  { label: "Spent", value: formatMoney(sumOf("spent")), icon: "lucide-receipt" },
  { label: "Remaining", value: formatMoney(sumOf("amount") - sumOf("spent")), icon: "lucide-piggy-bank" },
]);
const submitBudget = () => saveBudget.submit({ category: category.value, amount: amount.value });
</script>

<template>
  <PageTitle title="Budgets" />

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <div class="grid grid-cols-3 gap-3">
      <div v-for="card in summary" :key="card.label" class="rounded-6 border bg-surface-elevation-1 p-4">
        <div class="flex items-start justify-between">
          <p class="text-xs font-medium uppercase tracking-wide text-ink-gray-5">{{ card.label }}</p>
          <span class="grid size-8 place-content-center rounded-6 bg-surface-gray-2">
            <span :class="card.icon" class="size-4 text-ink-gray-6" aria-hidden="true" />
          </span>
        </div>
        <p class="mt-2 text-xl font-semibold text-ink-gray-9">{{ card.value }}</p>
      </div>
    </div>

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
