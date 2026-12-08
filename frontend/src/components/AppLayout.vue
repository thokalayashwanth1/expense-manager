<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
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

defineProps({ profile: { type: Object, required: true } });

const route = useRoute();
const router = useRouter();
const isMobile = useIsMobile();
const showMore = ref(false);

const links = [
  { to: "/", label: "Dashboard", icon: "lucide-layout-dashboard" },
  { to: "/expenses", label: "Expenses", icon: "lucide-receipt" },
  { to: "/budgets", label: "Budgets", icon: "lucide-wallet" },
  { to: "/dependents", label: "Dependents", icon: "lucide-users" },
  { to: "/categories", label: "Categories", icon: "lucide-tags" },
  { to: "/reports", label: "Reports", icon: "lucide-trending-up" },
  { to: "/telegram", label: "Telegram", icon: "lucide-send" },
];
const primary = links.slice(0, 4);
const more = links.slice(4);

const { confirmSignOut } = useSignOut();
const { toggleTheme, themeLabel, themeIcon } = useTheme();

const menuItems = [{ label: "Sign out", icon: "lucide-log-out", onClick: confirmSignOut }];
const isActive = (to) => route.path === to;
const go = (to) => {
  showMore.value = false;
  router.push(to);
};
</script>

<template>
  <MobileShell v-if="isMobile">
    <router-view />

    <BottomSheet v-model:open="showMore" title="More">
      <div class="space-y-1 px-2 pb-4">
        <button
          v-for="link in more"
          :key="link.to"
          type="button"
          class="flex h-11 w-full items-center gap-3 rounded-5 px-3 text-left text-lg text-ink-gray-8"
          @click="go(link.to)"
        >
          <span :class="link.icon" class="size-5 shrink-0 text-ink-gray-5" aria-hidden="true" />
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
          <span class="lucide-log-out size-5 shrink-0" aria-hidden="true" />
          Sign out
        </button>
      </div>
    </BottomSheet>

    <template #nav>
      <MobileNav>
        <MobileNavItem
          v-for="link in primary"
          :key="link.to"
          :label="link.label"
          :icon="link.icon"
          :active="isActive(link.to)"
          @click="go(link.to)"
        />
        <MobileNavItem
          label="More"
          icon="lucide-ellipsis"
          :active="more.some((link) => isActive(link.to))"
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
          <SidebarItem
            v-for="link in links"
            :key="link.to"
            :label="link.label"
            :icon="link.icon"
            :route="link.to"
          />
        </div>
        <SidebarItem :label="themeLabel" :icon="themeIcon" @click="toggleTheme" />
        <SidebarCollapseToggle />
      </Sidebar>
    </template>
    <router-view />
  </DesktopShell>
</template>
