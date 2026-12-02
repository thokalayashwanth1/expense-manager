<script setup>
import { reactive, ref } from "vue";
import { Button, FormControl, Switch, createResource } from "frappe-ui";
import { createAction } from "../api";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";
import { formatMoney } from "../format";

const form = reactive({ full_name: "", email: "", password: "" });
const allowances = reactive({});
const error = ref("");
const openCategories = ref("");

const dependents = createResource({ url: "expense_manager.api.get_dependents", auto: true });
const categories = createResource({ url: "expense_manager.api.get_allowed_categories", auto: true });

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
  onSuccess: () => dependents.reload(),
});

const saveBlocked = createAction({
  success: "Categories updated",
  url: "expense_manager.api.set_dependent_categories",
  onSuccess: () => dependents.reload(),
});

const submitDependent = () => addDependent.submit({ ...form });
const submitAllowance = (dependent) =>
  setPocketMoney.submit({ dependent: dependent.name, amount: allowances[dependent.name] });

const toggleCategory = (dependent, category) => {
  const blocked = new Set(dependent.blocked);
  if (!blocked.delete(category)) blocked.add(category);
  saveBlocked.submit({ dependent: dependent.name, blocked: [...blocked] });
};
const toggleOpen = (name) => (openCategories.value = openCategories.value === name ? "" : name);
</script>

<template>
  <PageTitle title="Dependents" />

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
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

    <SectionCard
      title="Pocket money this month"
      :empty-text="dependents.data && !dependents.data.length ? 'No dependents yet.' : ''"
    >
      <ul class="divide-y">
        <li v-for="dependent in dependents.data" :key="dependent.name" class="py-3">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p class="text-base font-medium text-ink-gray-8">{{ dependent.dependent_name }}</p>
              <p class="text-sm text-ink-gray-5">
                {{ formatMoney(dependent.balance) }} left of {{ formatMoney(dependent.allocated) }} · spent
                {{ formatMoney(dependent.spent) }}
              </p>
            </div>
            <div class="flex items-center gap-2">
              <FormControl v-model="allowances[dependent.name]" type="number" placeholder="Amount" />
              <Button label="Set" variant="subtle" :disabled="!allowances[dependent.name]" @click="submitAllowance(dependent)" />
              <Button variant="outline" @click="toggleOpen(dependent.name)">
                Categories<span v-if="dependent.blocked.length"> ({{ dependent.blocked.length }} off)</span>
              </Button>
            </div>
          </div>
          <div v-if="openCategories === dependent.name" class="mt-3 rounded-6 bg-surface-gray-1 p-3">
            <p class="mb-2 text-xs text-ink-gray-5">Switch a category off to stop {{ dependent.dependent_name }} using it.</p>
            <div class="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
              <label v-for="category in categories.data" :key="category" class="flex items-center justify-between gap-3 text-sm text-ink-gray-8">
                <span>{{ category }}</span>
                <Switch
                  :model-value="!dependent.blocked.includes(category)"
                  @update:model-value="toggleCategory(dependent, category)"
                />
              </label>
            </div>
          </div>
        </li>
      </ul>
    </SectionCard>
  </div>
</template>
