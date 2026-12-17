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
  event_name: 'a_task',
  task_name: 'movie_task',
};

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
  testing.value = true;
  try {
    const resp = await fetch(form.value.webhook_url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        event: form.value.event_name || 'a_task',
        task: { name: form.value.task_name || 'movie_task' },
      }),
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
          _createVNode(_component_VRow, { class: "mt-2" }, {
            default: _withCtx(() => [
              _createVNode(_component_VCol, {
                cols: "12",
                md: "6"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VTextField, {
                    modelValue: form.value.event_name,
                    "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.value.event_name) = $event)),
                    label: "event",
                    placeholder: "a_task"
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              }),
              _createVNode(_component_VCol, {
                cols: "12",
                md: "6"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VTextField, {
                    modelValue: form.value.task_name,
                    "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((form.value.task_name) = $event)),
                    label: "task.name",
                    placeholder: "movie_task"
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              })
            ]),
            _: 1
          }),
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
