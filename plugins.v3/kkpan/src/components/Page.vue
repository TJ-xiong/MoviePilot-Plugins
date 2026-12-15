<script setup>
import { computed, onMounted, ref } from 'vue'

const props = defineProps({
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'Kkpan' },
  show_switch: { type: Boolean, default: true },
})
const emit = defineEmits(['close', 'switch'])

const base = computed(() => `plugin/${props.pluginId || 'Kkpan'}`)

const account = ref(null)
const sync = ref({ uploaded_count: 0, scanning: false })
const testMsg = ref('')
const tab = ref('account')

const files = ref([])
const filesParent = ref('0')
const filesBreadcrumb = ref([{ fid: '0', name: '网盘根目录' }])
const filesLoading = ref(false)

function unwrap(res) {
  if (res && typeof res === 'object' && 'success' in res) {
    if (!res.success) throw new Error(res.message || '请求失败')
    return res.data
  }
  return res
}

function fmtBytes(n) {
  n = Number(n || 0)
  if (!n) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  let i = 0
  while (n >= 1024 && i < units.length - 1) { n /= 1024; i++ }
  return `${n.toFixed(i === 0 ? 0 : 1)} ${units[i]}`
}

function memberLabel(t) {
  const m = String(t || '').toUpperCase()
  if (m.includes('SUPER') || m.includes('VIP')) return '超级会员'
  if (m.includes('NORMAL') || m.includes('FREE')) return '普通用户'
  if (m) return t
  return '未知'
}

async function loadAccount() {
  try {
    account.value = unwrap(await props.api.get(`${base.value}/account`))
  } catch (e) {
    account.value = { connected: false, error: e?.message || '获取失败' }
  }
}

async function loadSync() {
  try {
    sync.value = unwrap(await props.api.get(`${base.value}/sync/status`)) || sync.value
  } catch (e) { /* ignore */ }
}

async function testConnection() {
  testMsg.value = ''
  try {
    const res = await props.api.get(`${base.value}/test`)
    testMsg.value = res?.success ? '连接成功' : (res?.message || '连接失败')
  } catch (e) {
    testMsg.value = e?.message || '连接失败'
  }
}

async function triggerScan() {
  try {
    const res = await props.api.post(`${base.value}/scan`, {})
    testMsg.value = res?.message || '已提交扫描任务'
    setTimeout(loadSync, 1500)
  } catch (e) {
    testMsg.value = e?.message || '触发失败'
  }
}

async function loadFiles(fid) {
  filesLoading.value = true
  try {
    const data = unwrap(await props.api.get(`${base.value}/files`, { params: { parent_id: fid } }))
    filesParent.value = data.parent_id || fid
    files.value = data.items || []
  } catch (e) {
    files.value = []
  } finally {
    filesLoading.value = false
  }
}

async function enterDir(item) {
  filesBreadcrumb.value = [...filesBreadcrumb.value, { fid: item.fid, name: item.name }]
  await loadFiles(item.fid)
}

async function gotoCrumb(i) {
  filesBreadcrumb.value = filesBreadcrumb.value.slice(0, i + 1)
  await loadFiles(filesBreadcrumb.value[i].fid)
}

function switchTab() {
  emit('switch')
}

onMounted(async () => {
  await loadAccount()
  await loadSync()
  if (tab.value === 'files') await loadFiles('0')
})
</script>

<template>
  <div>
    <VCard class="mb-4">
      <VCardItem>
        <VCardTitle>夸克网盘同步</VCardTitle>
        <template #append>
          <VBtn v-if="show_switch" icon="mdi-cog-outline" variant="text" size="small" @click="switchTab" />
          <VBtn icon="mdi-close" variant="text" size="small" @click="emit('close')" />
        </template>
      </VCardItem>
      <VCardText>
        <VTabs v-model="tab">
          <VTab value="account">账号与同步</VTab>
          <VTab value="files">文件浏览</VTab>
        </VTabs>
      </VCardText>
    </VCard>

    <template v-if="tab === 'account'">
      <VCard class="mb-4">
        <VCardItem><VCardTitle>账号状态</VCardTitle></VCardItem>
        <VCardText v-if="account">
          <VAlert v-if="!account.connected" :type="account.error ? 'error' : 'warning'" variant="tonal" class="mb-3">
            {{ account.error || '未连接：请先到「设置」里扫码登录或填写 Cookie' }}
          </VAlert>

          <VRow v-if="account.connected">
            <VCol cols="12" md="4">
              <div class="text-caption text-medium-emphasis">会员类型</div>
              <div class="text-h6">{{ memberLabel(account.member_type) }}</div>
            </VCol>
            <VCol cols="12" md="4">
              <div class="text-caption text-medium-emphasis">已用空间</div>
              <div class="text-h6">{{ fmtBytes(account.space_used) }}</div>
            </VCol>
            <VCol cols="12" md="4">
              <div class="text-caption text-medium-emphasis">总空间</div>
              <div class="text-h6">{{ fmtBytes(account.space_total) }}</div>
            </VCol>
          </VRow>

          <template v-if="account.connected && account.space_total">
            <VProgressLinear
              :model-value="account.space_total ? (account.space_used / account.space_total) * 100 : 0"
              color="primary"
              height="10"
              rounded
              class="mt-3"
            />
            <div class="text-caption mt-1 text-medium-emphasis">
              剩余 {{ fmtBytes(account.space_free) }}
            </div>
          </template>
        </VCardText>
      </VCard>

      <VCard>
        <VCardItem><VCardTitle>同步</VCardTitle></VCardItem>
        <VCardText>
          <div class="d-flex align-center ga-2 mb-3">
            <VBtn color="primary" variant="tonal" prepend-icon="mdi-cloud-upload-outline" :loading="sync.scanning" @click="triggerScan">
              立即同步
            </VBtn>
            <VBtn variant="text" prepend-icon="mdi-check-network-outline" @click="testConnection">测试连接</VBtn>
            <span v-if="testMsg" class="text-caption">{{ testMsg }}</span>
          </div>
          <VAlert type="info" variant="tonal" density="compact">
            已同步文件数：{{ sync.uploaded_count || 0 }} 个
          </VAlert>
        </VCardText>
      </VCard>
    </template>

    <template v-else>
      <VCard>
        <VCardItem>
          <VCardTitle>夸克文件</VCardTitle>
        </VCardItem>
        <VCardText>
          <div class="d-flex align-center mb-3" style="gap: 4px; flex-wrap: wrap;">
            <template v-for="(crumb, i) in filesBreadcrumb" :key="crumb.fid">
              <span v-if="i > 0" class="text-caption">/</span>
              <VChip size="small" :color="i === filesBreadcrumb.length - 1 ? 'primary' : 'default'" variant="tonal" @click="gotoCrumb(i)">
                {{ crumb.name }}
              </VChip>
            </template>
          </div>

          <VProgressLinear v-if="filesLoading" indeterminate color="primary" class="mb-2" />

          <VList density="compact" max-height="480" class="overflow-y-auto">
            <VListItem v-for="item in files" :key="item.fid">
              <template #prepend>
                <VIcon :icon="item.is_dir ? 'mdi-folder-outline' : 'mdi-file-video-outline'" />
              </template>
              <VListItemTitle>{{ item.name }}</VListItemTitle>
              <template #subtitle>
                <span v-if="!item.is_dir">{{ fmtBytes(item.size) }}</span>
              </template>
              <template #append>
                <VBtn v-if="item.is_dir" size="small" variant="text" @click="enterDir(item)">进入</VBtn>
              </template>
            </VListItem>
            <VListItem v-if="!filesLoading && !files.length">
              <VListItemTitle class="text-caption text-medium-emphasis">此目录为空</VListItemTitle>
            </VListItem>
          </VList>
        </VCardText>
      </VCard>
    </template>
  </div>
</template>
