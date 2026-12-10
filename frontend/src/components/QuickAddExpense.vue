<script setup>
import { computed, reactive, ref, watch } from "vue";
import { Button, Dialog, FormControl, createResource } from "frappe-ui";
import { createAction } from "../api";

const show = defineModel({ type: Boolean, default: false });
const emit = defineEmits(["added"]);

const form = reactive({ category: "", amount: "", description: "" });
const error = ref("");

watch(show, (open) => {
  if (!open) error.value = "";
});

const categories = createResource({ url: "expense_manager.api.get_allowed_categories", auto: true });

const addExpense = createAction({
  success: "Expense added",
  url: "expense_manager.api.add_expense",
  onSuccess: () => {
    Object.assign(form, { category: "", amount: "", description: "" });
    error.value = "";
    show.value = false;
    emit("added");
  },
  onError: (err) => (error.value = err.messages?.[0] || "Could not add the expense"),
});

const categoryOptions = computed(() =>
  (categories.data || []).map((name) => ({ label: name, value: name })),
);
const submit = () => addExpense.submit({ ...form });
</script>

<template>
  <Dialog v-model="show" title="Quick add expense">
    <div class="space-y-3">
      <FormControl v-model="form.category" type="select" :options="categoryOptions" placeholder="Category" />
      <FormControl v-model="form.amount" type="number" placeholder="Amount" />
      <FormControl v-model="form.description" type="text" placeholder="What was it for?" />
      <p v-if="error" class="text-sm text-ink-red-5">{{ error }}</p>
      <div class="flex justify-end gap-2 pt-2">
        <Button variant="subtle" label="Cancel" @click="show = false" />
        <Button
          variant="solid"
          label="Add expense"
          :disabled="!form.category || !form.amount"
          :loading="addExpense.loading"
          @click="submit"
        />
      </div>
    </div>
  </Dialog>
</template>
