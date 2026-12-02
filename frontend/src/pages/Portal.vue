<script setup>
import { computed, reactive, ref } from "vue";
import { Button, FormControl, createListResource, createResource, dialog } from "frappe-ui";
import { List, ListCell, ListRow } from "frappe-ui/list";
import { createAction } from "../api";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
import TelegramLink from "../components/TelegramLink.vue";
import { useSignOut } from "../composables/useSignOut";
import { formatMoney } from "../format";

const props = defineProps({ profile: { type: Object, required: true } });
const { confirmSignOut } = useSignOut();
const form = reactive({ category: "", amount: "", description: "" });
const error = ref("");

const balance = createResource({
  url: "expense_manager.expense_manager.doctype.dependent.dependent.get_pocket_money_balance",
  params: { dependent: props.profile.dependent },
  auto: true,
});
const categories = createResource({ url: "expense_manager.api.get_allowed_categories", auto: true });
const expenses = createListResource({
  doctype: "Expense",
  fields: ["name", "amount", "category", "description", "expense_date"],
  orderBy: "creation desc",
  pageLength: 10,
  auto: true,
});

const refresh = () => {
  balance.reload();
  expenses.reload();
};

const addExpense = createAction({
  success: "Expense added",
  url: "expense_manager.api.add_expense",
  onSuccess: () => {
    Object.assign(form, { category: "", amount: "", description: "" });
    error.value = "";
    refresh();
  },
  onError: (err) => (error.value = err.messages?.[0] || "Could not add the expense"),
});

const rollOver = createAction({
  success: "Moved to savings",
  url: "expense_manager.expense_manager.doctype.dependent.dependent.roll_over_to_savings",
  params: { dependent: props.profile.dependent },
  onSuccess: refresh,
});

const remaining = computed(() => balance.data?.balance ?? 0);
const overspent = computed(() => remaining.value < 0);
const percentUsed = computed(() => {
  const allocated = balance.data?.allocated || 0;
  return allocated ? Math.min(((allocated - remaining.value) / allocated) * 100, 100) : 0;
});
const categoryOptions = computed(() =>
  (categories.data || []).map((name) => ({ label: name, value: name })),
);

const submitExpense = () => addExpense.submit({ ...form });

const confirmRollOver = () =>
  dialog.confirm({
    title: `Move ${formatMoney(remaining.value)} to savings?`,
    message: "This uses up what is left of this month's pocket money.",
    confirmLabel: "Move to savings",
    onConfirm: () => rollOver.submit(),
  });
</script>

<template>
  <PageTitle title="My pocket money">
    <template #actions>
      <Button variant="ghost" icon-left="lucide-log-out" label="Sign out" @click="confirmSignOut" />
    </template>
  </PageTitle>

  <div class="mx-auto w-full max-w-[560px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <section>
      <p class="text-sm text-ink-gray-5">Hi {{ profile.full_name }}</p>
      <p v-if="overspent" class="mt-1 text-3xl font-semibold text-ink-red-5">
        Overspent by {{ formatMoney(-remaining) }}
      </p>
      <template v-else>
        <p class="mt-1 text-3xl font-semibold text-ink-gray-9">{{ formatMoney(remaining) }}</p>
        <p class="text-sm text-ink-gray-5">left this month</p>
      </template>

      <div class="mt-3 h-2 rounded bg-surface-gray-2">
        <div
          class="h-2 rounded"
          :class="overspent ? 'bg-surface-red-7' : 'bg-surface-gray-7'"
          :style="{ width: `${percentUsed}%` }"
        />
      </div>
      <p class="mt-2 text-sm text-ink-gray-6">
        Allocated {{ formatMoney(balance.data?.allocated) }} · Spent {{ formatMoney(balance.data?.spent) }} ·
        Saved this month {{ formatMoney(balance.data?.saved) }}
      </p>
      <p class="mt-1 text-sm text-ink-gray-6">
        Total savings: <span class="font-medium">{{ formatMoney(balance.data?.total_savings) }}</span>
      </p>
      <Button
        class="mt-3"
        variant="subtle"
        label="Roll over to savings"
        :disabled="!(remaining > 0)"
        @click="confirmRollOver"
      />
    </section>

    <SectionCard title="Add an expense">
      <div class="space-y-3">
        <FormControl v-model="form.category" type="select" :options="categoryOptions" placeholder="Category" />
        <FormControl v-model="form.amount" type="number" placeholder="Amount" />
        <FormControl v-model="form.description" type="text" placeholder="What was it for?" />
        <p v-if="error" class="text-sm text-ink-red-5">{{ error }}</p>
        <Button
          variant="solid"
          label="Add expense"
          :disabled="!form.category || !form.amount"
          :loading="addExpense.loading"
          @click="submitExpense"
        />
      </div>
    </SectionCard>

    <SectionCard title="Recent expenses">
      <p v-if="expenses.data && !expenses.data.length" class="text-sm text-ink-gray-5">Nothing spent yet.</p>
      <List class="-mx-3" :columns="['minmax(0,1fr)', 'auto']" :row-height="48">
        <ListRow v-for="expense in expenses.data" :key="expense.name">
          <ListCell>
            <span class="truncate text-base text-ink-gray-8">
              {{ expense.category }}<span v-if="expense.description"> · {{ expense.description }}</span>
            </span>
          </ListCell>
          <ListCell class="justify-end">
            <span class="text-base font-medium text-ink-gray-8">{{ formatMoney(expense.amount) }}</span>
          </ListCell>
        </ListRow>
      </List>
    </SectionCard>

    <TelegramLink />
  </div>
</template>
