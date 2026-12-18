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
  request_body: '{"event": "a_task", "task": {"name": "movie_task"}}',
  events: ['transfer.complete'],
}

const EVENT_OPTIONS = [
  { title: '整理完成', value: 'transfer.complete' },
  { title: '整理失败', value: 'transfer.failed' },
  { title: '字幕整理完成', value: 'transfer.subtitle.complete' },
  { title: '字幕整理失败', value: 'transfer.subtitle.failed' },
  { title: '音频整理完成', value: 'transfer.audio.complete' },
  { title: '音频整理失败', value: 'transfer.audio.failed' },
  { title: '添加下载', value: 'download.added' },
  { title: '删除下载任务', value: 'download.deleted' },
  { title: '删除下载源文件', value: 'downloadfile.deleted' },
  { title: '删除历史记录', value: 'history.deleted' },
  { title: '添加订阅', value: 'subscribe.added' },
  { title: '订阅已调整', value: 'subscribe.modified' },
  { title: '订阅已删除', value: 'subscribe.deleted' },
  { title: '订阅已完成', value: 'subscribe.complete' },
  { title: '站点已刷新', value: 'site.refreshed' },
  { title: '站点已更新', value: 'site.updated' },
  { title: '站点已删除', value: 'site.deleted' },
  { title: '刮削元数据', value: 'metadata.scrape' },
  { title: '系统错误', value: 'system.error' },
  { title: '收到用户消息', value: 'user.message' },
  { title: '收到Webhook消息', value: 'webhook.message' },
  { title: '发送消息通知', value: 'notice.message' },
  { title: '触发插件动作', value: 'plugin.action' },
  { title: '触发插件事件', value: 'plugin.triggered' },
  { title: '插件重载', value: 'plugin.reload' },
  { title: '执行命令', value: 'command.excute' },
  { title: '消息交互动作', value: 'message.action' },
  { title: '执行工作流', value: 'workflow.execute' },
  { title: '模块重载', value: 'module.reload' },
  { title: '配置项更新', value: 'config.updated' },
  { title: 'Agent Tokens 用量', value: 'agent.tokens.usage' },
]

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
  let payload
  try {
    payload = form.value.request_body ? JSON.parse(form.value.request_body) : {}
  } catch (e) {
    testResult.value = `请求体 JSON 解析失败：${e?.message || e}`
    return
  }
  testing.value = true
  try {
    const resp = await fetch(form.value.webhook_url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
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

      <VSelect
        v-model="form.events"
        :items="EVENT_OPTIONS"
        label="监听事件"
        multiple
        chips
        closable-chips
        class="mt-4"
        hint="勾选要监听并触发 Webhook 的广播事件"
        persistent-hint
      />

      <VTextarea
        v-model="form.request_body"
        label="请求体 JSON"
        placeholder='{"event": "a_task", "task": {"name": "movie_task"}}'
        rows="4"
        auto-grow
        class="mt-4"
        hint="发送到 Webhook 的请求体，需为合法 JSON"
        persistent-hint
      />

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
