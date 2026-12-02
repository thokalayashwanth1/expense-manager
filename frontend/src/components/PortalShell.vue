<script setup>
import { DesktopShell, MobileShell } from "frappe-ui";
import { useIsMobile } from "../composables/useIsMobile";

const isMobile = useIsMobile();
</script>

<template>
  <MobileShell v-if="isMobile"><slot /></MobileShell>
  <DesktopShell v-else><slot /></DesktopShell>
</template>
