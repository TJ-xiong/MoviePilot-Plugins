<script setup>
defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'TransferWebhook' },
  show_switch: { type: Boolean, default: true },
})
const emit = defineEmits(['close', 'switch'])
</script>

<template>
  <VCard>
    <VCardItem>
      <VCardTitle>整理完成 Webhook</VCardTitle>
      <template #append>
        <VBtn v-if="show_switch" icon="mdi-cog-outline" variant="text" size="small" @click="emit('switch')" />
        <VBtn icon="mdi-close" variant="text" size="small" @click="emit('close')" />
      </template>
    </VCardItem>
    <VCardText>
      <VAlert type="info" variant="tonal">
        监听「整理完成」事件，向配置的 Webhook 发送通知。请在「设置」页填写 Webhook 地址，并用「发送测试 Webhook」按钮验证。
      </VAlert>
    </VCardText>
  </VCard>
</template>
