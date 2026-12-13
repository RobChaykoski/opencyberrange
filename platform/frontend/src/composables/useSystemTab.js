import { ref } from 'vue'

// Which System sub-tab is showing. Module state so it survives leaving the
// admin System tab and coming back, which is how this behaved while it lived in
// Admin.vue. The page's entry points (release banner, attention list, capacity
// card) set it before the System tab has mounted.
const subTab = ref('health')

export function useSystemTab() {
  return { subTab }
}
