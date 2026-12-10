import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import modalDialog from './directives/modalDialog'
import { installChunkReloadRecovery } from './utils/chunkReload'
import { installRoutePrefetch } from './utils/routePrefetch'

// A tab that stays open across a deploy keeps the old entry bundle and asks for
// lazy chunks that the new image no longer contains. Reload once so the learner
// lands on the current build instead of a page where every route fails.
installChunkReloadRecovery(router)

// Start a heavy view's chunk as soon as the pointer or focus reaches its link,
// so the first visit does not pay the whole download after the click.
installRoutePrefetch(router)

const app = createApp(App)
app.config.errorHandler = (error, instance, info) => {
  console.error('Unhandled UI error:', error, info)
  window.dispatchEvent(new CustomEvent('ocr:app-error', { detail: { error } }))
}
app.use(router)
app.directive('modal-dialog', modalDialog)
app.mount('#app')
