import { computed } from "vue";
import { useColorScheme } from "frappe-ui";

export function useTheme() {
  const { resolvedColorScheme, toggleColorScheme } = useColorScheme();
  const isDark = computed(() => resolvedColorScheme.value === "dark");

  return {
    toggleTheme: toggleColorScheme,
    themeLabel: computed(() => (isDark.value ? "Light mode" : "Dark mode")),
    themeIcon: computed(() => (isDark.value ? "lucide-sun" : "lucide-moon")),
  };
}
