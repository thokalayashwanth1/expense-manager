<script setup>
import { computed, reactive, ref } from "vue";
import { Avatar, Button, FormControl, MultiSelect, createResource } from "frappe-ui";
import { createAction } from "../api";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
import { barClass, formatMoney } from "../format";

const form = reactive({ full_name: "", email: "", password: "" });
const allowances = reactive({});
const drafts = reactive({});
const error = ref("");
const openCategories = ref("");

const dependents = createResource({ url: "expense_manager.api.get_dependents", auto: true });
const categories = createResource({ url: "expense_manager.api.get_allowed_categories", auto: true });
const categoryOptions = computed(() => (categories.data || []).map((name) => ({ label: name, value: name })));

const addDependent = createAction({
  success: "Dependent added",
  url: "expense_manager.api.add_dependent",
  onSuccess: () => {
    Object.assign(form, { full_name: "", email: "", password: "" });
    error.value = "";
    dependents.reload();
  },
  onError: (err) => (error.value = err.messages?.[0] || "Could not add the dependent"),
});

const setPocketMoney = createAction({
  success: "Pocket money updated",
  url: "expense_manager.api.set_pocket_money",
  onSuccess: (_data, params) => {
    allowances[params.dependent] = "";
    dependents.reload();
  },
});

const saveBlocked = createAction({
  success: "Categories updated",
  url: "expense_manager.api.set_dependent_categories",
  onSuccess: () => dependents.reload(),
});

const usedPercent = (dependent) =>
  dependent.allocated ? Math.round((dependent.spent / dependent.allocated) * 100) : 0;

const submitDependent = () => addDependent.submit({ ...form });
const submitAllowance = (dependent) =>
  setPocketMoney.submit({ dependent: dependent.name, amount: allowances[dependent.name] });

const saveDraft = (dependent) => {
  const blocked = drafts[dependent.name];
  delete drafts[dependent.name];
  if (blocked && [...blocked].sort().join() !== [...dependent.blocked].sort().join()) {
    saveBlocked.submit({ dependent: dependent.name, blocked });
  }
};
const toggleOpen = (name) => (openCategories.value = openCategories.value === name ? "" : name);
</script>

<template>
  <PageTitle title="Dependents" />

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <div v-if="dependents.data && !dependents.data.length" class="rounded-6 border p-6 text-center text-sm text-ink-gray-5">
      No dependents yet. Add one below to give them pocket money.
    </div>

    <div class="grid gap-3 md:grid-cols-2">
      <section
        v-for="dependent in dependents.data"
        :key="dependent.name"
        class="space-y-3 rounded-6 border bg-surface-elevation-1 p-4"
      >
        <div class="flex items-center gap-3">
          <Avatar :label="dependent.dependent_name" size="xl" />
          <div class="min-w-0 flex-1">
            <p class="truncate text-base font-semibold text-ink-gray-9">{{ dependent.dependent_name }}</p>
            <p class="truncate text-xs text-ink-gray-5">{{ dependent.user }}</p>
          </div>
          <div class="text-right">
            <p class="text-lg font-semibold" :class="dependent.balance < 0 ? 'text-ink-red-5' : 'text-ink-gray-9'">
              {{ formatMoney(dependent.balance) }}
            </p>
            <p class="text-xs text-ink-gray-5">{{ dependent.balance < 0 ? "overspent" : "left" }}</p>
          </div>
        </div>

        <div>
          <div class="h-1.5 rounded bg-surface-gray-2">
            <div
              class="h-1.5 rounded"
              :class="barClass(usedPercent(dependent))"
              :style="{ width: `${Math.min(usedPercent(dependent), 100)}%` }"
            />
          </div>
          <p class="mt-1 text-xs text-ink-gray-5">
            {{ formatMoney(dependent.spent) }} spent of {{ formatMoney(dependent.allocated) }} allocated
          </p>
        </div>

        <div class="flex items-center gap-2">
          <FormControl v-model="allowances[dependent.name]" type="number" placeholder="New allowance" class="flex-1" />
          <Button label="Set" variant="subtle" :disabled="!allowances[dependent.name]" @click="submitAllowance(dependent)" />
        </div>

        <Button variant="ghost" icon-left="lucide-sliders-horizontal" @click="toggleOpen(dependent.name)">
          Categories<span v-if="dependent.blocked.length"> ({{ dependent.blocked.length }} off)</span>
        </Button>
        <div v-if="openCategories === dependent.name" class="rounded-6 bg-surface-gray-1 p-3">
          <p class="mb-2 text-xs text-ink-gray-5">Select the categories {{ dependent.dependent_name }} cannot use.</p>
          <MultiSelect
            :model-value="drafts[dependent.name] ?? dependent.blocked"
            :options="categoryOptions"
            placeholder="No categories blocked"
            @update:model-value="(value) => (drafts[dependent.name] = value)"
            @update:open="(open) => !open && saveDraft(dependent)"
          />
        </div>
      </section>
    </div>

    <SectionCard title="Add a dependent">
      <div class="space-y-3">
        <div class="grid gap-3 md:grid-cols-3">
          <FormControl v-model="form.full_name" type="text" placeholder="Full name" />
          <FormControl v-model="form.email" type="email" placeholder="Email (their login)" autocomplete="off" />
          <FormControl v-model="form.password" type="password" placeholder="Password" autocomplete="new-password" />
        </div>
        <p v-if="error" class="text-sm text-ink-red-5">{{ error }}</p>
        <Button
          variant="solid"
          label="Add dependent"
          :disabled="!form.full_name || !form.email || !form.password"
          :loading="addDependent.loading"
          @click="submitDependent"
        />
      </div>
    </SectionCard>
  </div>
</template>
