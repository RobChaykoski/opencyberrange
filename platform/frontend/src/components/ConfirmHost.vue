<template>
  <ConfirmDialog
    :open="dialogState.open"
    :title="dialogState.title"
    :message="dialogState.message"
    :confirm-label="dialogState.confirmLabel"
    :cancel-label="dialogState.cancelLabel"
    :danger="dialogState.danger"
    :require-text="dialogState.requireText"
    :text-label="dialogState.textLabel"
    :prompt="dialogState.prompt"
    :placeholder="dialogState.placeholder"
    :min-length="dialogState.minLength"
    :help-text="dialogState.helpText"
    :initial-value="dialogState.initialValue"
    @confirm="onConfirm"
    @cancel="cancelDialog"
  />
</template>

<script setup>
import ConfirmDialog from './ConfirmDialog.vue'
import { cancelDialog, dialogState, resolveDialog } from '../composables/useConfirm'

function onConfirm(value) {
  resolveDialog(dialogState.prompt ? (value ?? '') : true)
}
</script>
