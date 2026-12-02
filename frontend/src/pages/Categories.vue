<script setup>
import { computed, ref } from "vue";
import { Button, FormControl, createListResource, dialog, toast } from "frappe-ui";
import { List, ListCell, ListRow } from "frappe-ui/list";
import { createAction } from "../api";
import PageTitle from "../components/PageTitle.vue";
import SectionCard from "../components/SectionCard.vue";

const newCategory = ref("");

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

  <div class="mx-auto w-full max-w-[940px] space-y-5 px-3 pb-10 pt-5 sm:px-5">
    <SectionCard title="Add category">
      <div class="flex gap-2">
        <FormControl v-model="newCategory" type="text" placeholder="e.g. Groceries" />
        <Button variant="solid" label="Add" :disabled="!newCategory" :loading="categories.insert.loading" @click="addCategory" />
      </div>
    </SectionCard>

    <SectionCard title="Active" :empty-text="categories.data && !active.length ? 'No active categories.' : ''">
      <List class="-mx-3" :columns="['minmax(0,1fr)', 'auto']" :row-height="48">
        <ListRow v-for="row in active" :key="row.name">
          <ListCell><span class="text-base text-ink-gray-8">{{ row.name }}</span></ListCell>
          <ListCell class="justify-end">
            <Button variant="subtle" theme="red" label="Archive" @click="archive(row)" />
          </ListCell>
        </ListRow>
      </List>
    </SectionCard>

    <SectionCard v-if="archived.length" title="Archived">
      <List class="-mx-3" :columns="['minmax(0,1fr)', 'auto']" :row-height="48">
        <ListRow v-for="row in archived" :key="row.name">
          <ListCell><span class="text-base text-ink-gray-5">{{ row.name }}</span></ListCell>
          <ListCell class="justify-end">
            <Button variant="subtle" label="Restore" @click="restore(row)" />
          </ListCell>
        </ListRow>
      </List>
    </SectionCard>
  </div>
</template>
