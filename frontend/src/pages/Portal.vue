
<script setup>
import { computed, ref, watch } from "vue";
import {
  Button,
  TabButtons,
  createListResource,
  createResource,
  dialog,
} from "frappe-ui";
import { DonutChart } from "frappe-ui/charts";
import { List, ListCell, ListRow } from "frappe-ui/list";

import { createAction } from "../api";
import PageTitle from "../components/PageTitle.vue";
import QuickAddExpense from "../components/QuickAddExpense.vue";
import SectionCard from "../components/SectionCard.vue";
import StatCard from "../components/StatCard.vue";
import TelegramLink from "../components/TelegramLink.vue";
import TopCategories from "../components/TopCategories.vue";
import { useSignOut } from "../composables/useSignOut";
import { formatMoney, totalsBy } from "../format";

const props = defineProps({
  profile: {
    type: Object,
    required: true,
  },
});

const { confirmSignOut } = useSignOut();

const period = ref("month");
const showQuickAdd = ref(false);

const periodOptions = [
  { label: "This week", value: "week" },
  { label: "This month", value: "month" },
];

// Pocket money balance
const balance = createResource({
  url: "expense_manager.expense_manager.doctype.dependent.dependent.get_pocket_money_balance",
  params: {
    dependent: props.profile.dependent,
  },
  auto: true,
});

// Spending report
const report = createResource({
  url: "expense_manager.api.get_expense_report",
  params: {
    period: period.value,
  },
  auto: true,
});

// Recent expenses
const expenses = createListResource({
  doctype: "Expense",
  fields: [
    "name",
    "amount",
    "category",
    "description",
    "expense_date",
  ],
  orderBy: "creation desc",
  pageLength: 5,
  auto: true,
});

watch(period, (value) => {
  report.submit({ period: value });
});

// Refresh dashboard data
const refresh = () => {
  balance.reload();
  report.reload();
  expenses.reload();
};

// Roll over pocket money
const rollOver = createAction({
  success: "Moved to savings",
  url: "expense_manager.expense_manager.doctype.dependent.dependent.roll_over_to_savings",
  params: {
    dependent: props.profile.dependent,
  },
  onSuccess: refresh,
});

// Confirm savings rollover
const confirmRollOver = () =>
  dialog.confirm({
    title: `Move ${formatMoney(remaining.value)} to savings?`,
    message:
      "This uses up what is left of this month's pocket money.",
    confirmLabel: "Move to savings",
    onConfirm: () => rollOver.submit(),
  });

// Greeting
const greeting = computed(() => {
  const hour = new Date().getHours();

  return hour < 12
    ? "Good morning"
    : hour < 17
      ? "Good afternoon"
      : "Good evening";
});

const today = new Date().toLocaleDateString("en-IN", {
  weekday: "long",
  day: "numeric",
  month: "long",
});

// The server only allows a manual rollover on the last day of the month
const isLastDay = (() => {
  const now = new Date();
  return new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate() === now.getDate();
})();

// Balance calculations
const remaining = computed(
  () => balance.data?.balance ?? 0
);

const overspent = computed(
  () => remaining.value < 0
);

const allocated = computed(
  () => balance.data?.allocated || 0
);

const percentUsed = computed(() =>
  allocated.value
    ? Math.round(
        ((allocated.value - remaining.value) /
          allocated.value) *
          100
      )
    : 0
);

// Category calculations
const byCategory = computed(() =>
  totalsBy(report.data || [], "category")
);

const totalSpent = computed(() =>
  byCategory.value.reduce(
    (sum, item) => sum + item.total,
    0
  )
);

// Dashboard cards
const cards = computed(() => [
  {
    label: overspent.value
      ? "Overspent by"
      : "Left this month",
    value: formatMoney(Math.abs(remaining.value)),
    hint: `${percentUsed.value}% of pocket money used`,
    icon: overspent.value
      ? "lucide-triangle-alert"
      : "lucide-wallet",
    percent: percentUsed.value,
    alert: overspent.value,
  },
  {
    label: "Allocated",
    value: formatMoney(allocated.value),
    hint: "this month",
    icon: "lucide-target",
  },
  {
    label: "Spent",
    value: formatMoney(balance.data?.spent),
    hint: "this month",
    icon: "lucide-receipt",
  },
  {
    label: "Total savings",
    value: formatMoney(balance.data?.total_savings),
    hint: `${formatMoney(balance.data?.saved)} saved this month`,
    icon: "lucide-piggy-bank",
  },
]);
</script>

<template>
  <!-- Page header -->
  <PageTitle title="My pocket money">
    <template #actions>
      <TabButtons
        v-model="period"
        :options="periodOptions"
      />

      <div
        id="portal-add-expense"
        class="scroll-mt-4"
      >
        <Button
          variant="solid"
          icon-left="lucide-plus"
          label="New expense"
          @click="showQuickAdd = true"
        />
      </div>

      <Button
        variant="ghost"
        icon="lucide-log-out"
        aria-label="Sign out"
        @click="confirmSignOut"
      />
    </template>
  </PageTitle>

  <!-- Main dashboard -->
  <div
    id="portal-overview"
    class="mx-auto w-full max-w-[1100px] space-y-5 px-3 pb-10 pt-5 sm:px-5"
  >

    <!-- Welcome section -->
    <div>
      <h1 class="text-xl font-semibold text-ink-gray-9">
        {{ greeting }}, {{ profile.full_name }}
      </h1>

      <p class="mt-1 text-sm text-ink-gray-5">
        {{ today }} · here's where your pocket money went
      </p>
    </div>

    <!-- Summary cards -->
    <div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <StatCard
        v-for="card in cards"
        :key="card.label"
        v-bind="card"
      />
    </div>

    <!-- Category analytics -->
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

      <TopCategories
        :items="byCategory"
        :total="totalSpent"
      />

    </div>

    <!-- Recent expenses and savings -->
    <div class="grid gap-3 lg:grid-cols-2">

      <!-- Recent expenses -->
      <div
        id="portal-recent-expenses"
        class="scroll-mt-4"
      >
        <SectionCard title="Recent expenses">

          <p
            v-if="expenses.data && !expenses.data.length"
            class="text-sm text-ink-gray-5"
          >
            Nothing spent yet.
          </p>

          <List
            class="-mx-3"
            :columns="['minmax(0,1fr)', 'auto']"
            :row-height="48"
          >

            <ListRow
              v-for="expense in expenses.data"
              :key="expense.name"
            >

              <ListCell>
                <span class="truncate text-base text-ink-gray-8">
                  {{ expense.category }}
                  <span v-if="expense.description">
                    · {{ expense.description }}
                  </span>
                </span>
              </ListCell>

              <ListCell class="justify-end">
                <span class="text-base font-medium text-ink-gray-8">
                  {{ formatMoney(expense.amount) }}
                </span>
              </ListCell>

            </ListRow>
          </List>

        </SectionCard>
      </div>

      <!-- Savings and Telegram -->
      <div class="space-y-3">

        <SectionCard title="Savings">

          <p class="text-sm text-ink-gray-6">
            Put what is left of this month's pocket money into your savings.
          </p>

          <Button
            class="mt-3"
            variant="subtle"
            icon-left="lucide-piggy-bank"
            label="Roll over to savings"
            :disabled="!(remaining > 0) || !isLastDay"
            @click="confirmRollOver"
          />

          <p v-if="!isLastDay" class="mt-1 text-xs text-ink-gray-5">
            You can roll over on the last day of the month. Anything left moves to savings automatically after that.
          </p>

        </SectionCard>

        <!-- Telegram navigation target -->
        <div
          id="portal-telegram"
          class="scroll-mt-4"
        >
          <TelegramLink />
        </div>

      </div>
    </div>

  </div>

  <!-- Quick expense modal -->
  <QuickAddExpense
    v-model="showQuickAdd"
    @added="refresh"
  />

</template>
