import { importShared } from './__federation_fn_import-054b33c3.js';

const {createTextVNode:_createTextVNode,resolveComponent:_resolveComponent,withCtx:_withCtx,createVNode:_createVNode,openBlock:_openBlock,createBlock:_createBlock,createCommentVNode:_createCommentVNode} = await importShared('vue');



const _sfc_main = {
  __name: 'Page',
  props: {
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'TransferWebhook' },
  show_switch: { type: Boolean, default: true },
},
  emits: ['close', 'switch'],
  setup(__props, { emit: __emit }) {


const emit = __emit;

return (_ctx, _cache) => {
  const _component_VCardTitle = _resolveComponent("VCardTitle");
  const _component_VBtn = _resolveComponent("VBtn");
  const _component_VCardItem = _resolveComponent("VCardItem");
  const _component_VAlert = _resolveComponent("VAlert");
  const _component_VCardText = _resolveComponent("VCardText");
  const _component_VCard = _resolveComponent("VCard");

  return (_openBlock(), _createBlock(_component_VCard, null, {
    default: _withCtx(() => [
      _createVNode(_component_VCardItem, null, {
        append: _withCtx(() => [
          (__props.show_switch)
            ? (_openBlock(), _createBlock(_component_VBtn, {
                key: 0,
                icon: "mdi-cog-outline",
                variant: "text",
                size: "small",
                onClick: _cache[0] || (_cache[0] = $event => (emit('switch')))
              }))
            : _createCommentVNode("", true),
          _createVNode(_component_VBtn, {
            icon: "mdi-close",
            variant: "text",
            size: "small",
            onClick: _cache[1] || (_cache[1] = $event => (emit('close')))
          })
        ]),
        default: _withCtx(() => [
          _createVNode(_component_VCardTitle, null, {
            default: _withCtx(() => [...(_cache[2] || (_cache[2] = [
              _createTextVNode("整理完成 Webhook", -1)
            ]))]),
            _: 1
          })
        ]),
        _: 1
      }),
      _createVNode(_component_VCardText, null, {
        default: _withCtx(() => [
          _createVNode(_component_VAlert, {
            type: "info",
            variant: "tonal"
          }, {
            default: _withCtx(() => [...(_cache[3] || (_cache[3] = [
              _createTextVNode(" 监听广播事件（整理、下载、订阅、站点等，可在「设置」页多选），命中后向配置的 Webhook 发送 JSON 请求体。请在「设置」页填写 Webhook 地址、请求体 JSON，并勾选要监听的事件，用「发送测试 Webhook」按钮验证。 ", -1)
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
