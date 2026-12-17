<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'TransferWebhook' },
})
const emit = defineEmits(['save', 'close', 'switch'])

const DEFAULTS = {
  enabled: false,
  notify: true,
  webhook_url: '',
  event_name: 'a_task',
  task_name: 'movie_task',
}

const form = ref({ ...DEFAULTS, ...(props.initialConfig || {}) })
watch(() => props.initialConfig, (v) => { form.value = { ...DEFAULTS, ...(v || {}) } })

const testing = ref(false)
const testResult = ref('')
const testOk = ref(false)

async function sendTest() {
  testResult.value = ''
  testOk.value = false
  if (!form.value.webhook_url) {
    testResult.value = '请先填写 Webhook 地址'
    return
  }
  testing.value = true
  try {
    const resp = await fetch(form.value.webhook_url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        event: form.value.event_name || 'a_task',
        task: { name: form.value.task_name || 'movie_task' },
      }),
    })
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
    testOk.value = true
    testResult.value = '发送成功'
  } catch (e) {
    testOk.value = false
    testResult.value = `发送失败：${e?.message || e}`
  } finally {
    testing.value = false
  }
}

function save() {
  emit('save', { ...form.value })
}
</script>

<template>
  <VCard>
    <VCardItem>
      <VCardTitle>整理完成 Webhook · 设置</VCardTitle>
      <template #append>
        <VBtn icon="mdi-close" variant="text" size="small" @click="emit('close')" />
      </template>
    </VCardItem>

    <VCardText>
      <VRow>
        <VCol cols="12" md="6">
          <VSwitch v-model="form.enabled" label="启用插件" color="primary" hide-details />
        </VCol>
        <VCol cols="12" md="6">
          <VSwitch v-model="form.notify" label="发送结果站内通知" color="primary" hide-details />
        </VCol>
      </VRow>

      <VTextField
        v-model="form.webhook_url"
        label="Webhook 地址"
        placeholder="http://127.0.0.1:8024/webhook/9dfb5769ad483e83"
        class="mt-4"
      />

      <VRow class="mt-2">
        <VCol cols="12" md="6">
          <VTextField v-model="form.event_name" label="event" placeholder="a_task" />
        </VCol>
        <VCol cols="12" md="6">
          <VTextField v-model="form.task_name" label="task.name" placeholder="movie_task" />
        </VCol>
      </VRow>

      <VBtn
        class="mt-4"
        color="primary"
        variant="tonal"
        block
        prepend-icon="mdi-send"
        :loading="testing"
        @click="sendTest"
      >
        发送测试 Webhook
      </VBtn>

      <VAlert
        v-if="testResult"
        class="mt-3"
        :type="testOk ? 'success' : 'error'"
        variant="tonal"
        density="compact"
      >
        {{ testResult }}
      </VAlert>
    </VCardText>

    <VCardActions>
      <VSpacer />
      <VBtn variant="text" @click="emit('close')">取消</VBtn>
      <VBtn color="primary" @click="save">保存</VBtn>
    </VCardActions>
  </VCard>
</template>
