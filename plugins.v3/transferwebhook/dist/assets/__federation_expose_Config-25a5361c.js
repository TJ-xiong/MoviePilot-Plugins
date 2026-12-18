import { importShared } from './__federation_fn_import-054b33c3.js';

const {createTextVNode:_createTextVNode,resolveComponent:_resolveComponent,withCtx:_withCtx,createVNode:_createVNode,toDisplayString:_toDisplayString,openBlock:_openBlock,createBlock:_createBlock,createCommentVNode:_createCommentVNode} = await importShared('vue');


const {ref,watch} = await importShared('vue');



const _sfc_main = {
  __name: 'Config',
  props: {
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'TransferWebhook' },
},
  emits: ['save', 'close', 'switch'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;

const DEFAULTS = {
  enabled: false,
  notify: true,
  webhook_url: '',
  request_body: '{"event": "a_task", "task": {"name": "movie_task"}}',
  events: ['transfer.complete'],
};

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
];

const form = ref({ ...DEFAULTS, ...(props.initialConfig || {}) });
watch(() => props.initialConfig, (v) => { form.value = { ...DEFAULTS, ...(v || {}) }; });

const testing = ref(false);
const testResult = ref('');
const testOk = ref(false);

async function sendTest() {
  testResult.value = '';
  testOk.value = false;
  if (!form.value.webhook_url) {
    testResult.value = '请先填写 Webhook 地址';
    return
  }
  let payload;
  try {
    payload = form.value.request_body ? JSON.parse(form.value.request_body) : {};
  } catch (e) {
    testResult.value = `请求体 JSON 解析失败：${e?.message || e}`;
    return
  }
  testing.value = true;
  try {
    const resp = await fetch(form.value.webhook_url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
    testOk.value = true;
    testResult.value = '发送成功';
  } catch (e) {
    testOk.value = false;
    testResult.value = `发送失败：${e?.message || e}`;
  } finally {
    testing.value = false;
  }
}

function save() {
  emit('save', { ...form.value });
}

return (_ctx, _cache) => {
  const _component_VCardTitle = _resolveComponent("VCardTitle");
  const _component_VBtn = _resolveComponent("VBtn");
  const _component_VCardItem = _resolveComponent("VCardItem");
  const _component_VSwitch = _resolveComponent("VSwitch");
  const _component_VCol = _resolveComponent("VCol");
  const _component_VRow = _resolveComponent("VRow");
  const _component_VTextField = _resolveComponent("VTextField");
  const _component_VSelect = _resolveComponent("VSelect");
  const _component_VTextarea = _resolveComponent("VTextarea");
  const _component_VAlert = _resolveComponent("VAlert");
  const _component_VCardText = _resolveComponent("VCardText");
  const _component_VSpacer = _resolveComponent("VSpacer");
  const _component_VCardActions = _resolveComponent("VCardActions");
  const _component_VCard = _resolveComponent("VCard");

  return (_openBlock(), _createBlock(_component_VCard, null, {
    default: _withCtx(() => [
      _createVNode(_component_VCardItem, null, {
        append: _withCtx(() => [
          _createVNode(_component_VBtn, {
            icon: "mdi-close",
            variant: "text",
            size: "small",
            onClick: _cache[0] || (_cache[0] = $event => (emit('close')))
          })
        ]),
        default: _withCtx(() => [
          _createVNode(_component_VCardTitle, null, {
            default: _withCtx(() => [...(_cache[7] || (_cache[7] = [
              _createTextVNode("整理完成 Webhook · 设置", -1)
            ]))]),
            _: 1
          })
        ]),
        _: 1
      }),
      _createVNode(_component_VCardText, null, {
        default: _withCtx(() => [
          _createVNode(_component_VRow, null, {
            default: _withCtx(() => [
              _createVNode(_component_VCol, {
                cols: "12",
                md: "6"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VSwitch, {
                    modelValue: form.value.enabled,
                    "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((form.value.enabled) = $event)),
                    label: "启用插件",
                    color: "primary",
                    "hide-details": ""
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              }),
              _createVNode(_component_VCol, {
                cols: "12",
                md: "6"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VSwitch, {
                    modelValue: form.value.notify,
                    "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.value.notify) = $event)),
                    label: "发送结果站内通知",
                    color: "primary",
                    "hide-details": ""
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              })
            ]),
            _: 1
          }),
          _createVNode(_component_VTextField, {
            modelValue: form.value.webhook_url,
            "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((form.value.webhook_url) = $event)),
            label: "Webhook 地址",
            placeholder: "http://127.0.0.1:8024/webhook/9dfb5769ad483e83",
            class: "mt-4"
          }, null, 8, ["modelValue"]),
          _createVNode(_component_VSelect, {
            modelValue: form.value.events,
            "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.value.events) = $event)),
            items: EVENT_OPTIONS,
            label: "监听事件",
            multiple: "",
            chips: "",
            "closable-chips": "",
            class: "mt-4",
            hint: "勾选要监听并触发 Webhook 的广播事件",
            "persistent-hint": ""
          }, null, 8, ["modelValue"]),
          _createVNode(_component_VTextarea, {
            modelValue: form.value.request_body,
            "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((form.value.request_body) = $event)),
            label: "请求体 JSON",
            placeholder: "{\"event\": \"a_task\", \"task\": {\"name\": \"movie_task\"}}",
            rows: "4",
            "auto-grow": "",
            class: "mt-4",
            hint: "发送到 Webhook 的请求体，需为合法 JSON",
            "persistent-hint": ""
          }, null, 8, ["modelValue"]),
          _createVNode(_component_VBtn, {
            class: "mt-4",
            color: "primary",
            variant: "tonal",
            block: "",
            "prepend-icon": "mdi-send",
            loading: testing.value,
            onClick: sendTest
          }, {
            default: _withCtx(() => [...(_cache[8] || (_cache[8] = [
              _createTextVNode(" 发送测试 Webhook ", -1)
            ]))]),
            _: 1
          }, 8, ["loading"]),
          (testResult.value)
            ? (_openBlock(), _createBlock(_component_VAlert, {
                key: 0,
                class: "mt-3",
                type: testOk.value ? 'success' : 'error',
                variant: "tonal",
                density: "compact"
              }, {
                default: _withCtx(() => [
                  _createTextVNode(_toDisplayString(testResult.value), 1)
                ]),
                _: 1
              }, 8, ["type"]))
            : _createCommentVNode("", true)
        ]),
        _: 1
      }),
      _createVNode(_component_VCardActions, null, {
        default: _withCtx(() => [
          _createVNode(_component_VSpacer),
          _createVNode(_component_VBtn, {
            variant: "text",
            onClick: _cache[6] || (_cache[6] = $event => (emit('close')))
          }, {
            default: _withCtx(() => [...(_cache[9] || (_cache[9] = [
              _createTextVNode("取消", -1)
            ]))]),
            _: 1
          }),
          _createVNode(_component_VBtn, {
            color: "primary",
            onClick: save
          }, {
            default: _withCtx(() => [...(_cache[10] || (_cache[10] = [
              _createTextVNode("保存", -1)
            ]))]),
            _: 1
          })
        ]),
        _: 1
      })
    ]),
    _: 1
  }))
}
}

};

export { _sfc_main as default };
