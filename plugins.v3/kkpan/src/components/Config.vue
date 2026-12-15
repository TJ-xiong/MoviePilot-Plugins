<script setup>
import { computed, onUnmounted, ref, watch } from 'vue'

const props = defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'Kkpan' },
})
const emit = defineEmits(['save', 'close', 'switch'])

const base = computed(() => `plugin/${props.pluginId || 'Kkpan'}`)

const DEFAULTS = {
  enabled: false,
  upload_on_transfer: true,
  notify: true,
  cron: '0 * * * *',
  cookie: '',
  target_folder_id: '0',
  root_folder_id: '0',
  conflict_policy: 'overwrite',
  watch_dirs: '',
}

const form = ref({ ...DEFAULTS, ...(props.initialConfig || {}) })
watch(() => props.initialConfig, (v) => {
  form.value = { ...DEFAULTS, ...(v || {}) }
})

const conflictOptions = [
  { title: '覆盖同名文件', value: 'overwrite' },
  { title: '跳过已存在', value: 'skip' },
  { title: '自动重命名', value: 'rename' },
  { title: '存在则报错', value: 'fail' },
]

function unwrap(res) {
  if (res && typeof res === 'object' && 'success' in res) {
    if (!res.success) throw new Error(res.message || '请求失败')
    return res.data
  }
  return res
}

function save() {
  emit('save', { ...form.value })
}

// ---------------- 扫码登录 ----------------
const qrDialog = ref(false)
const qrImage = ref('')
const qrStateId = ref('')
const qrLeft = ref(0)
const qrMessage = ref('')
const qrPolling = ref(false)
let qrTimer = null

async function startQrLogin() {
  qrMessage.value = ''
  qrImage.value = ''
  try {
    const data = unwrap(await props.api.post(`${base.value}/qrcode`, {}))
    qrStateId.value = data.state_id || ''
    qrImage.value = data.qr_image_base64 || ''
    qrLeft.value = Number(data.expires_in || 300)
    qrDialog.value = true
    qrPolling.value = true
    pollQr()
    qrTimer = setInterval(() => {
      qrLeft.value = Math.max(0, qrLeft.value - 1)
      if (qrLeft.value <= 0) {
        stopQr()
        qrMessage.value = '二维码已过期，请重新获取'
      }
    }, 1000)
  } catch (e) {
    qrMessage.value = e?.message || '获取二维码失败'
  }
}

async function pollQr() {
  if (!qrPolling.value || !qrStateId.value) return
  try {
    const data = unwrap(await props.api.get(`${base.value}/qrcode/poll`, { params: { state_id: qrStateId.value } }))
    if (data.status === 'success') {
      stopQr()
      qrMessage.value = '登录成功，Cookie 已保存'
      form.value.cookie = data.cookie || ''
      qrDialog.value = false
      save()
    } else if (data.status === 'failed' || data.status === 'expired') {
      stopQr()
      qrMessage.value = data.message || '登录失败'
    } else {
      setTimeout(pollQr, 2000)
    }
  } catch (e) {
    setTimeout(pollQr, 2500)
  }
}

function stopQr() {
  qrPolling.value = false
  if (qrTimer) {
    clearInterval(qrTimer)
    qrTimer = null
  }
}

// ---------------- 目录选择器 ----------------
const folderDialog = ref(false)
const folderBreadcrumb = ref([])
const folderItems = ref([])
const folderLoading = ref(false)

async function openFolderPicker() {
  folderBreadcrumb.value = [{ fid: '0', name: '网盘根目录' }]
  folderDialog.value = true
  await loadFolders('0')
}

async function loadFolders(fid) {
  folderLoading.value = true
  try {
    const data = unwrap(await props.api.get(`${base.value}/folders`, { params: { parent_id: fid } }))
    folderItems.value = data || []
  } catch (e) {
    folderItems.value = []
  } finally {
    folderLoading.value = false
  }
}

async function enterFolder(item) {
  folderBreadcrumb.value = [...folderBreadcrumb.value, { fid: item.fid, name: item.name }]
  await loadFolders(item.fid)
}

async function gotoBreadcrumb(index) {
  folderBreadcrumb.value = folderBreadcrumb.value.slice(0, index + 1)
  await loadFolders(folderBreadcrumb.value[index].fid)
}

function selectFolder(item) {
  form.value.target_folder_id = item.fid
  folderDialog.value = false
}

function selectCurrentFolder() {
  const last = folderBreadcrumb.value[folderBreadcrumb.value.length - 1]
  if (last) form.value.target_folder_id = last.fid
  folderDialog.value = false
}

const targetFolderLabel = computed(() =>
  form.value.target_folder_id === '0' ? '网盘根目录' : `目录 ID：${form.value.target_folder_id}`
)

onUnmounted(() => stopQr())
</script>

<template>
  <VCard>
    <VCardItem>
      <VCardTitle>夸克网盘同步 · 设置</VCardTitle>
      <template #append>
        <VBtn icon="mdi-close" variant="text" size="small" @click="emit('close')" />
      </template>
    </VCardItem>

    <VCardText>
      <VRow>
        <VCol cols="12" md="4">
          <VSwitch v-model="form.enabled" label="启用插件" color="primary" hide-details />
        </VCol>
        <VCol cols="12" md="4">
          <VSwitch v-model="form.upload_on_transfer" label="入库完成后自动上传" color="primary" hide-details />
        </VCol>
        <VCol cols="12" md="4">
          <VSwitch v-model="form.notify" label="完成后发送通知" color="primary" hide-details />
        </VCol>
      </VRow>

      <VDivider class="my-4" />

      <div class="d-flex align-center mb-2">
        <span class="text-subtitle-1">夸克登录</span>
        <VBtn class="ml-3" color="primary" variant="tonal" prepend-icon="mdi-qrcode-scan" @click="startQrLogin">
          扫码登录
        </VBtn>
      </div>
      <VTextarea
        v-model="form.cookie"
        label="Cookie"
        rows="3"
        auto-grow
        placeholder="扫码登录成功后会自动写入；也可从浏览器开发者工具粘贴 Cookie"
        hide-details
      />

      <VDivider class="my-4" />

      <VRow>
        <VCol cols="12" md="6">
          <VTextField v-model="form.cron" label="定时扫描（cron）" placeholder="0 * * * *" hint="每小时执行一次；留空可停用定时扫描" persistent-hint />
        </VCol>
        <VCol cols="12" md="6">
          <VSelect v-model="form.conflict_policy" :items="conflictOptions" label="同名文件处理" />
        </VCol>
      </VRow>

      <VRow class="mt-2">
        <VCol cols="12">
          <div class="d-flex align-center">
            <VTextField v-model="form.target_folder_id" :label="`上传目标目录：${targetFolderLabel}`" readonly hide-details class="flex-grow-1" />
            <VBtn class="ml-2" variant="outlined" prepend-icon="mdi-folder-open-outline" @click="openFolderPicker">选择目录</VBtn>
          </div>
        </VCol>
      </VRow>

      <VTextarea
        v-model="form.watch_dirs"
        label="本地监控目录（每行一个）"
        rows="3"
        auto-grow
        class="mt-4"
        hint="MoviePilot 本地媒体库/下载目录的绝对路径，每行一个"
        persistent-hint
      />
    </VCardText>

    <VCardActions>
      <VSpacer />
      <VBtn variant="text" @click="emit('close')">取消</VBtn>
      <VBtn color="primary" variant="flat" @click="save">保存</VBtn>
    </VCardActions>

    <!-- 扫码登录对话框 -->
    <VDialog v-model="qrDialog" max-width="360">
      <VCard>
        <VCardItem>
          <VCardTitle>扫码登录夸克网盘</VCardTitle>
          <template #append>
            <VBtn icon="mdi-close" variant="text" size="small" @click="qrDialog = false; stopQr()" />
          </template>
        </VCardItem>
        <VCardText class="text-center">
          <template v-if="qrImage">
            <img :src="qrImage" alt="登录二维码" style="width: 240px; height: 240px;" />
            <p class="mt-2 text-caption">请用夸克 App 扫码，二维码 {{ qrLeft }} 秒后过期</p>
          </template>
          <template v-else>
            <VProgressCircular indeterminate color="primary" />
            <p class="mt-2">正在生成二维码…</p>
          </template>
          <VAlert v-if="qrMessage" :type="qrMessage.includes('成功') ? 'success' : 'error'" variant="tonal" class="mt-3">
            {{ qrMessage }}
          </VAlert>
        </VCardText>
      </VCard>
    </VDialog>

    <!-- 目录选择器对话框 -->
    <VDialog v-model="folderDialog" max-width="560">
      <VCard>
        <VCardItem>
          <VCardTitle>选择上传目标目录</VCardTitle>
          <template #append>
            <VBtn icon="mdi-close" variant="text" size="small" @click="folderDialog = false" />
          </template>
        </VCardItem>
        <VCardText>
          <div class="d-flex align-center mb-3" style="gap: 4px; flex-wrap: wrap;">
            <template v-for="(crumb, i) in folderBreadcrumb" :key="crumb.fid">
              <span v-if="i > 0" class="text-caption">/</span>
              <VChip size="small" :color="i === folderBreadcrumb.length - 1 ? 'primary' : 'default'" variant="tonal" @click="gotoBreadcrumb(i)">
                {{ crumb.name }}
              </VChip>
            </template>
          </div>

          <VBtn block variant="tonal" color="primary" class="mb-3" @click="selectCurrentFolder">
            选择当前目录作为上传目标
          </VBtn>

          <VProgressLinear v-if="folderLoading" indeterminate color="primary" class="mb-2" />

          <VList v-if="!folderLoading" density="compact" max-height="360" class="overflow-y-auto">
            <VListItem v-for="item in folderItems" :key="item.fid">
              <template #prepend>
                <VIcon icon="mdi-folder-outline" />
              </template>
              <VListItemTitle>{{ item.name }}</VListItemTitle>
              <template #append>
                <VBtn size="small" variant="text" color="primary" @click="selectFolder(item)">选择</VBtn>
                <VBtn size="small" variant="text" @click="enterFolder(item)">进入</VBtn>
              </template>
            </VListItem>
            <VListItem v-if="!folderItems.length">
              <VListItemTitle class="text-caption text-medium-emphasis">此目录下没有子文件夹</VListItemTitle>
            </VListItem>
          </VList>
        </VCardText>
      </VCard>
    </VDialog>
  </VCard>
</template>
