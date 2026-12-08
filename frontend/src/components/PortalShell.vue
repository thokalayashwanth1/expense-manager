
<script setup>
import { ref } from "vue";
import {
  BottomSheet,
  DesktopShell,
  MobileNav,
  MobileNavItem,
  MobileShell,
  Sidebar,
  SidebarCollapseToggle,
  SidebarHeader,
  SidebarItem,
} from "frappe-ui";

import { useIsMobile } from "../composables/useIsMobile";
import { useSignOut } from "../composables/useSignOut";
import { useTheme } from "../composables/useTheme";

const props = defineProps({
  profile: {
    type: Object,
    required: true,
  },
});

const isMobile = useIsMobile();
const showMore = ref(false);
const activeSection = ref("portal-overview");

const links = [
  {
    id: "portal-overview",
    label: "Overview",
    icon: "lucide-layout-dashboard",
  },
  {
    id: "portal-add-expense",
    label: "Add expense",
    icon: "lucide-plus",
  },
  {
    id: "portal-recent-expenses",
    label: "Recent expenses",
    icon: "lucide-receipt",
  },
  {
    id: "portal-telegram",
    label: "Telegram",
    icon: "lucide-send",
  },
];

const primary = links.slice(0, 3);
const more = links.slice(3);

const { confirmSignOut } = useSignOut();
const { toggleTheme, themeLabel, themeIcon } = useTheme();

const menuItems = [
  {
    label: "Sign out",
    icon: "lucide-log-out",
    onClick: confirmSignOut,
  },
];

const go = (id) => {
  showMore.value = false;
  activeSection.value = id;

  document.getElementById(id)?.scrollIntoView({
    behavior: "smooth",
    block: "start",
  });
};
</script>

<template>
  <MobileShell v-if="isMobile">
    <slot />

    <BottomSheet v-model:open="showMore" title="More">
      <div class="space-y-1 px-2 pb-4">
        <button
          v-for="link in more"
          :key="link.id"
          type="button"
          class="flex h-11 w-full items-center gap-3 rounded-5 px-3 text-left text-lg text-ink-gray-8"
          @click="go(link.id)"
        >
          <span :class="link.icon" class="size-5 shrink-0 text-ink-gray-5" />
          {{ link.label }}
        </button>

        <button
          type="button"
          class="flex h-11 w-full items-center gap-3 rounded-5 px-3 text-left text-lg text-ink-gray-8"
          @click="toggleTheme"
        >
          <span :class="themeIcon" class="size-5 shrink-0 text-ink-gray-5" aria-hidden="true" />
          {{ themeLabel }}
        </button>
        <button
          type="button"
          class="flex h-11 w-full items-center gap-3 rounded-5 px-3 text-left text-lg text-ink-red-5"
          @click="confirmSignOut"
        >
          <span class="lucide-log-out size-5" />
          Sign out
        </button>
      </div>
    </BottomSheet>

    <template #nav>
      <MobileNav>
        <MobileNavItem
          v-for="link in primary"
          :key="link.id"
          :label="link.label"
          :icon="link.icon"
          :active="activeSection === link.id"
          @click="go(link.id)"
        />

        <MobileNavItem
          label="More"
          icon="lucide-ellipsis"
          :active="more.some(link => activeSection === link.id)"
          @click="showMore = true"
        />
      </MobileNav>
    </template>
  </MobileShell>

  <DesktopShell v-else>
    <template #sidebar>
      <Sidebar width="14rem" class="border-r">
        <SidebarHeader
          title="Expense Manager"
          :subtitle="profile.full_name"
          :show-logo="false"
          :menu-items="menuItems"
        />

        <div class="min-h-0 flex-1 space-y-0.5 overflow-y-auto px-2 pb-10 pt-0.5">
          <button
            v-for="link in links"
            :key="link.id"
            type="button"
            :class="[
              'flex h-9 w-full items-center gap-2 rounded-5 px-2 text-left text-base transition-colors',
              activeSection === link.id
                ? 'bg-surface-gray-2 font-medium text-ink-gray-9'
                : 'text-ink-gray-6 hover:bg-surface-gray-1 hover:text-ink-gray-9'
            ]"
            :aria-current="activeSection === link.id ? 'page' : undefined"
            @click="go(link.id)"
          >
            <span :class="link.icon" class="size-4 shrink-0" />
            {{ link.label }}
          </button>
        </div>

        <SidebarItem :label="themeLabel" :icon="themeIcon" @click="toggleTheme" />
        <SidebarCollapseToggle />
      </Sidebar>
    </template>

    <slot />
  </DesktopShell>
</template>
