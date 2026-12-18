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
        监听广播事件（整理、下载、订阅、站点等，可在「设置」页多选），命中后向配置的 Webhook 发送 JSON 请求体。请在「设置」页填写 Webhook 地址、请求体 JSON，并勾选要监听的事件，用「发送测试 Webhook」按钮验证。
      </VAlert>
    </VCardText>
  </VCard>
</template>
