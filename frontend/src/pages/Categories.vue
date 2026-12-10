<script setup>
import { computed, inject, ref } from "vue";
import { Button, FormControl, TabButtons, createListResource, dialog, toast } from "frappe-ui";
import { List, ListCell, ListHeader, ListHeaderCell, ListRow } from "frappe-ui/list";
import { createAction } from "../api";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";

const newCategory = ref("");
const tab = ref("active");
const isAdmin = inject("isAdmin", ref(false));

const categories = createListResource({
  doctype: "Expense Category",
  fields: ["name", "enabled"],
  orderBy: "name asc",
  pageLength: 100,
  auto: true,
});

const setEnabled = createAction({
  success: "Category updated",
  url: "expense_manager.api.set_category_enabled",
  onSuccess: () => categories.reload(),
});

const active = computed(() => (categories.data || []).filter((row) => row.enabled));
const archived = computed(() => (categories.data || []).filter((row) => !row.enabled));
const rows = computed(() => (tab.value === "active" ? active.value : archived.value));
const tabOptions = computed(() => [
  { label: `Active (${active.value.length})`, value: "active" },
  { label: `Archived (${archived.value.length})`, value: "archived" },
]);

const addCategory = () =>
  categories.insert.submit(
    { category_name: newCategory.value, enabled: 1 },
    {
      onSuccess: () => {
        newCategory.value = "";
        toast.success("Category added");
      },
      onError: () => toast.error("Could not add the category. If it exists, restore it from the archived list."),
    },
  );

const restore = (row) => setEnabled.submit({ category: row.name, enabled: 1 });

const archive = (row) =>
  dialog.danger({
    title: `Archive ${row.name}?`,
    message: "It disappears from forms and from the Telegram bot. Existing expenses keep it, and you can restore it later.",
    confirmLabel: "Archive",
    onConfirm: () => setEnabled.submit({ category: row.name, enabled: 0 }),
  });
</script>

<template>
  <PageTitle title="Categories" />

  <div class="mx-auto w-full max-w-3xl space-y-4 px-3 pb-10 pt-5 sm:px-5">
    <div class="flex flex-col items-center gap-3">
      <TabButtons v-model="tab" :options="tabOptions" />
      <div class="flex gap-2">
        <FormControl v-model="newCategory" type="text" placeholder="New category, e.g. Groceries" />
        <Button variant="solid" label="Add" :disabled="!newCategory" :loading="categories.insert.loading" @click="addCategory" />
      </div>
    </div>

    <SectionCard :empty-text="categories.data && !rows.length ? `No ${tab} categories.` : ''">
      <List class="list-row-px-3" :columns="isAdmin ? ['minmax(0,1fr)', '8rem'] : ['minmax(0,1fr)']" :row-height="48">
        <ListHeader>
          <ListHeaderCell>Category name</ListHeaderCell>
          <ListHeaderCell v-if="isAdmin" class="justify-end">Action</ListHeaderCell>
        </ListHeader>
        <ListRow v-for="row in rows" :key="row.name">
          <ListCell>
            <span class="text-base" :class="tab === 'active' ? 'text-ink-gray-8' : 'text-ink-gray-5'">{{ row.name }}</span>
          </ListCell>
          <ListCell v-if="isAdmin" class="justify-end">
            <Button v-if="tab === 'active'" variant="subtle" theme="red" label="Archive" @click="archive(row)" />
            <Button v-else variant="subtle" label="Restore" @click="restore(row)" />
          </ListCell>
        </ListRow>
      </List>
    </SectionCard>
  </div>
</template>
