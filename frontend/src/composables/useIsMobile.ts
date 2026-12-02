import { onMounted, onUnmounted, ref } from "vue";

export function useIsMobile(query = "(max-width: 767px)") {
  const media = window.matchMedia(query);
  const isMobile = ref(media.matches);
  const update = (event: MediaQueryListEvent) => (isMobile.value = event.matches);
  onMounted(() => media.addEventListener("change", update));
  onUnmounted(() => media.removeEventListener("change", update));
  return isMobile;
}
