import { computed, ref } from 'vue'

import api from '../api/axios'

// The release check is page-level state: the admin shell renders a banner above
// every tab and adds an attention item, while the System health panel renders
// the detail. Both read this one copy so a refresh in either place is seen by
// the other. The shell owns the poll (see Admin.vue); this module owns the data.
const releaseCheck = ref(null)
const releaseCheckLoading = ref(false)
const releaseCheckError = ref('')
const releasePanelOpen = ref(false)

const releaseStatusLabel = computed(() => {
  const status = releaseCheck.value?.status
  if (status === 'behind') return 'Update available'
  if (status === 'current') return 'Up to date'
  if (status === 'ahead') return 'Ahead of release'
  return 'Release check unavailable'
})

const releaseDocUrl = (path) => {
  if (!path) return 'https://github.com/RobChaykoski/opencyberrange'
  const tag = releaseCheck.value?.latest_tag
  return tag
    ? `https://github.com/RobChaykoski/opencyberrange/blob/${tag}/${path}`
    : `https://github.com/RobChaykoski/opencyberrange/blob/main/${path}`
}

const fetchReleaseCheck = async (force = false) => {
  releaseCheckLoading.value = true
  releaseCheckError.value = ''
  try {
    const { data } = await api.get('/admin/system/release', {
      params: force ? { force: true } : undefined,
    })
    releaseCheck.value = data
    if (data.status !== 'behind') releasePanelOpen.value = false
  } catch (e) {
    releaseCheckError.value =
      e.response?.data?.detail || 'Could not check the latest GitHub release.'
  } finally {
    releaseCheckLoading.value = false
  }
}

export function useReleaseCheck() {
  return {
    releaseCheck,
    releaseCheckLoading,
    releaseCheckError,
    releasePanelOpen,
    releaseStatusLabel,
    releaseDocUrl,
    fetchReleaseCheck,
  }
}
