import { importShared } from './__federation_fn_import-JrT3xvdd.js';

const {createTextVNode:_createTextVNode,resolveComponent:_resolveComponent,withCtx:_withCtx,createVNode:_createVNode,createElementVNode:_createElementVNode,toDisplayString:_toDisplayString,Fragment:_Fragment,openBlock:_openBlock,createElementBlock:_createElementBlock,createCommentVNode:_createCommentVNode,createBlock:_createBlock,renderList:_renderList} = await importShared('vue');


const _hoisted_1 = { class: "d-flex align-center mb-2" };
const _hoisted_2 = { class: "d-flex align-center" };
const _hoisted_3 = ["src"];
const _hoisted_4 = { class: "mt-2 text-caption" };
const _hoisted_5 = {
  class: "d-flex align-center mb-3",
  style: {"gap":"4px","flex-wrap":"wrap"}
};
const _hoisted_6 = {
  key: 0,
  class: "text-caption"
};

const {computed,onUnmounted,ref,watch} = await importShared('vue');



const _sfc_main = {
  __name: 'Config',
  props: {
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'Kkpan' },
},
  emits: ['save', 'close', 'switch'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;

const base = computed(() => `plugin/${props.pluginId || 'Kkpan'}`);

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
};

const form = ref({ ...DEFAULTS, ...(props.initialConfig || {}) });
watch(() => props.initialConfig, (v) => {
  form.value = { ...DEFAULTS, ...(v || {}) };
});

const conflictOptions = [
  { title: '覆盖同名文件', value: 'overwrite' },
  { title: '跳过已存在', value: 'skip' },
  { title: '自动重命名', value: 'rename' },
  { title: '存在则报错', value: 'fail' },
];

function unwrap(res) {
  if (res && typeof res === 'object' && 'success' in res) {
    if (!res.success) throw new Error(res.message || '请求失败')
    return res.data
  }
  return res
}

function save() {
  emit('save', { ...form.value });
}

// ---------------- 扫码登录 ----------------
const qrDialog = ref(false);
const qrImage = ref('');
const qrStateId = ref('');
const qrLeft = ref(0);
const qrMessage = ref('');
const qrPolling = ref(false);
let qrTimer = null;

async function startQrLogin() {
  qrMessage.value = '';
  qrImage.value = '';
  try {
    const data = unwrap(await props.api.post(`${base.value}/qrcode`, {}));
    qrStateId.value = data.state_id || '';
    qrImage.value = data.qr_image_base64 || '';
    qrLeft.value = Number(data.expires_in || 300);
    qrDialog.value = true;
    qrPolling.value = true;
    pollQr();
    qrTimer = setInterval(() => {
      qrLeft.value = Math.max(0, qrLeft.value - 1);
      if (qrLeft.value <= 0) {
        stopQr();
        qrMessage.value = '二维码已过期，请重新获取';
      }
    }, 1000);
  } catch (e) {
    qrMessage.value = e?.message || '获取二维码失败';
  }
}

async function pollQr() {
  if (!qrPolling.value || !qrStateId.value) return
  try {
    const data = unwrap(await props.api.get(`${base.value}/qrcode/poll`, { params: { state_id: qrStateId.value } }));
    if (data.status === 'success') {
      stopQr();
      qrMessage.value = '登录成功，Cookie 已保存';
      form.value.cookie = data.cookie || '';
      qrDialog.value = false;
      save();
    } else if (data.status === 'failed' || data.status === 'expired') {
      stopQr();
      qrMessage.value = data.message || '登录失败';
    } else {
      setTimeout(pollQr, 2000);
    }
  } catch (e) {
    setTimeout(pollQr, 2500);
  }
}

function stopQr() {
  qrPolling.value = false;
  if (qrTimer) {
    clearInterval(qrTimer);
    qrTimer = null;
  }
}

// ---------------- 目录选择器 ----------------
const folderDialog = ref(false);
const folderBreadcrumb = ref([]);
const folderItems = ref([]);
const folderLoading = ref(false);

async function openFolderPicker() {
  folderBreadcrumb.value = [{ fid: '0', name: '网盘根目录' }];
  folderDialog.value = true;
  await loadFolders('0');
}

async function loadFolders(fid) {
  folderLoading.value = true;
  try {
    const data = unwrap(await props.api.get(`${base.value}/folders`, { params: { parent_id: fid } }));
    folderItems.value = data || [];
  } catch (e) {
    folderItems.value = [];
  } finally {
    folderLoading.value = false;
  }
}

async function enterFolder(item) {
  folderBreadcrumb.value = [...folderBreadcrumb.value, { fid: item.fid, name: item.name }];
  await loadFolders(item.fid);
}

async function gotoBreadcrumb(index) {
  folderBreadcrumb.value = folderBreadcrumb.value.slice(0, index + 1);
  await loadFolders(folderBreadcrumb.value[index].fid);
}

function selectFolder(item) {
  form.value.target_folder_id = item.fid;
  folderDialog.value = false;
}

function selectCurrentFolder() {
  const last = folderBreadcrumb.value[folderBreadcrumb.value.length - 1];
  if (last) form.value.target_folder_id = last.fid;
  folderDialog.value = false;
}

const targetFolderLabel = computed(() =>
  form.value.target_folder_id === '0' ? '网盘根目录' : `目录 ID：${form.value.target_folder_id}`
);

onUnmounted(() => stopQr());

return (_ctx, _cache) => {
  const _component_VCardTitle = _resolveComponent("VCardTitle");
  const _component_VBtn = _resolveComponent("VBtn");
  const _component_VCardItem = _resolveComponent("VCardItem");
  const _component_VSwitch = _resolveComponent("VSwitch");
  const _component_VCol = _resolveComponent("VCol");
  const _component_VRow = _resolveComponent("VRow");
  const _component_VDivider = _resolveComponent("VDivider");
  const _component_VTextarea = _resolveComponent("VTextarea");
  const _component_VTextField = _resolveComponent("VTextField");
  const _component_VSelect = _resolveComponent("VSelect");
  const _component_VCardText = _resolveComponent("VCardText");
  const _component_VSpacer = _resolveComponent("VSpacer");
  const _component_VCardActions = _resolveComponent("VCardActions");
  const _component_VProgressCircular = _resolveComponent("VProgressCircular");
  const _component_VAlert = _resolveComponent("VAlert");
  const _component_VCard = _resolveComponent("VCard");
  const _component_VDialog = _resolveComponent("VDialog");
  const _component_VChip = _resolveComponent("VChip");
  const _component_VProgressLinear = _resolveComponent("VProgressLinear");
  const _component_VIcon = _resolveComponent("VIcon");
  const _component_VListItemTitle = _resolveComponent("VListItemTitle");
  const _component_VListItem = _resolveComponent("VListItem");
  const _component_VList = _resolveComponent("VList");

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
            default: _withCtx(() => [...(_cache[14] || (_cache[14] = [
              _createTextVNode("夸克网盘同步 · 设置", -1)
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
                md: "4"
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
                md: "4"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VSwitch, {
                    modelValue: form.value.upload_on_transfer,
                    "onUpdate:modelValue": _cache[2] || (_cache[2] = $event => ((form.value.upload_on_transfer) = $event)),
                    label: "入库完成后自动上传",
                    color: "primary",
                    "hide-details": ""
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              }),
              _createVNode(_component_VCol, {
                cols: "12",
                md: "4"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VSwitch, {
                    modelValue: form.value.notify,
                    "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((form.value.notify) = $event)),
                    label: "完成后发送通知",
                    color: "primary",
                    "hide-details": ""
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              })
            ]),
            _: 1
          }),
          _createVNode(_component_VDivider, { class: "my-4" }),
          _createElementVNode("div", _hoisted_1, [
            _cache[16] || (_cache[16] = _createElementVNode("span", { class: "text-subtitle-1" }, "夸克登录", -1)),
            _createVNode(_component_VBtn, {
              class: "ml-3",
              color: "primary",
              variant: "tonal",
              "prepend-icon": "mdi-qrcode-scan",
              onClick: startQrLogin
            }, {
              default: _withCtx(() => [...(_cache[15] || (_cache[15] = [
                _createTextVNode(" 扫码登录 ", -1)
              ]))]),
              _: 1
            })
          ]),
          _createVNode(_component_VTextarea, {
            modelValue: form.value.cookie,
            "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((form.value.cookie) = $event)),
            label: "Cookie",
            rows: "3",
            "auto-grow": "",
            placeholder: "扫码登录成功后会自动写入；也可从浏览器开发者工具粘贴 Cookie",
            "hide-details": ""
          }, null, 8, ["modelValue"]),
          _createVNode(_component_VDivider, { class: "my-4" }),
          _createVNode(_component_VRow, null, {
            default: _withCtx(() => [
              _createVNode(_component_VCol, {
                cols: "12",
                md: "6"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VTextField, {
                    modelValue: form.value.cron,
                    "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((form.value.cron) = $event)),
                    label: "定时扫描（cron）",
                    placeholder: "0 * * * *",
                    hint: "每小时执行一次；留空可停用定时扫描",
                    "persistent-hint": ""
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              }),
              _createVNode(_component_VCol, {
                cols: "12",
                md: "6"
              }, {
                default: _withCtx(() => [
                  _createVNode(_component_VSelect, {
                    modelValue: form.value.conflict_policy,
                    "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((form.value.conflict_policy) = $event)),
                    items: conflictOptions,
                    label: "同名文件处理"
                  }, null, 8, ["modelValue"])
                ]),
                _: 1
              })
            ]),
            _: 1
          }),
          _createVNode(_component_VRow, { class: "mt-2" }, {
            default: _withCtx(() => [
              _createVNode(_component_VCol, { cols: "12" }, {
                default: _withCtx(() => [
                  _createElementVNode("div", _hoisted_2, [
                    _createVNode(_component_VTextField, {
                      modelValue: form.value.target_folder_id,
                      "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((form.value.target_folder_id) = $event)),
                      label: `上传目标目录：${targetFolderLabel.value}`,
                      readonly: "",
                      "hide-details": "",
                      class: "flex-grow-1"
                    }, null, 8, ["modelValue", "label"]),
                    _createVNode(_component_VBtn, {
                      class: "ml-2",
                      variant: "outlined",
                      "prepend-icon": "mdi-folder-open-outline",
                      onClick: openFolderPicker
                    }, {
                      default: _withCtx(() => [...(_cache[17] || (_cache[17] = [
                        _createTextVNode("选择目录", -1)
                      ]))]),
                      _: 1
                    })
                  ])
                ]),
                _: 1
              })
            ]),
            _: 1
          }),
          _createVNode(_component_VTextarea, {
            modelValue: form.value.watch_dirs,
            "onUpdate:modelValue": _cache[8] || (_cache[8] = $event => ((form.value.watch_dirs) = $event)),
            label: "本地监控目录（每行一个）",
            rows: "3",
            "auto-grow": "",
            class: "mt-4",
            hint: "MoviePilot 本地媒体库/下载目录的绝对路径，每行一个",
            "persistent-hint": ""
          }, null, 8, ["modelValue"])
        ]),
        _: 1
      }),
      _createVNode(_component_VCardActions, null, {
        default: _withCtx(() => [
          _createVNode(_component_VSpacer),
          _createVNode(_component_VBtn, {
            variant: "text",
            onClick: _cache[9] || (_cache[9] = $event => (emit('close')))
          }, {
            default: _withCtx(() => [...(_cache[18] || (_cache[18] = [
              _createTextVNode("取消", -1)
            ]))]),
            _: 1
          }),
          _createVNode(_component_VBtn, {
            color: "primary",
            variant: "flat",
            onClick: save
          }, {
            default: _withCtx(() => [...(_cache[19] || (_cache[19] = [
              _createTextVNode("保存", -1)
            ]))]),
            _: 1
          })
        ]),
        _: 1
      }),
      _createVNode(_component_VDialog, {
        modelValue: qrDialog.value,
        "onUpdate:modelValue": _cache[11] || (_cache[11] = $event => ((qrDialog).value = $event)),
        "max-width": "360"
      }, {
        default: _withCtx(() => [
          _createVNode(_component_VCard, null, {
            default: _withCtx(() => [
              _createVNode(_component_VCardItem, null, {
                append: _withCtx(() => [
                  _createVNode(_component_VBtn, {
                    icon: "mdi-close",
                    variant: "text",
                    size: "small",
                    onClick: _cache[10] || (_cache[10] = $event => {qrDialog.value = false; stopQr();})
                  })
                ]),
                default: _withCtx(() => [
                  _createVNode(_component_VCardTitle, null, {
                    default: _withCtx(() => [...(_cache[20] || (_cache[20] = [
                      _createTextVNode("扫码登录夸克网盘", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }),
              _createVNode(_component_VCardText, { class: "text-center" }, {
                default: _withCtx(() => [
                  (qrImage.value)
                    ? (_openBlock(), _createElementBlock(_Fragment, { key: 0 }, [
                        _createElementVNode("img", {
                          src: qrImage.value,
                          alt: "登录二维码",
                          style: {"width":"240px","height":"240px"}
                        }, null, 8, _hoisted_3),
                        _createElementVNode("p", _hoisted_4, "请用夸克 App 扫码，二维码 " + _toDisplayString(qrLeft.value) + " 秒后过期", 1)
                      ], 64))
                    : (_openBlock(), _createElementBlock(_Fragment, { key: 1 }, [
                        _createVNode(_component_VProgressCircular, {
                          indeterminate: "",
                          color: "primary"
                        }),
                        _cache[21] || (_cache[21] = _createElementVNode("p", { class: "mt-2" }, "正在生成二维码…", -1))
                      ], 64)),
                  (qrMessage.value)
                    ? (_openBlock(), _createBlock(_component_VAlert, {
                        key: 2,
                        type: qrMessage.value.includes('成功') ? 'success' : 'error',
                        variant: "tonal",
                        class: "mt-3"
                      }, {
                        default: _withCtx(() => [
                          _createTextVNode(_toDisplayString(qrMessage.value), 1)
                        ]),
                        _: 1
                      }, 8, ["type"]))
                    : _createCommentVNode("", true)
                ]),
                _: 1
              })
            ]),
            _: 1
          })
        ]),
        _: 1
      }, 8, ["modelValue"]),
      _createVNode(_component_VDialog, {
        modelValue: folderDialog.value,
        "onUpdate:modelValue": _cache[13] || (_cache[13] = $event => ((folderDialog).value = $event)),
        "max-width": "560"
      }, {
        default: _withCtx(() => [
          _createVNode(_component_VCard, null, {
            default: _withCtx(() => [
              _createVNode(_component_VCardItem, null, {
                append: _withCtx(() => [
                  _createVNode(_component_VBtn, {
                    icon: "mdi-close",
                    variant: "text",
                    size: "small",
                    onClick: _cache[12] || (_cache[12] = $event => (folderDialog.value = false))
                  })
                ]),
                default: _withCtx(() => [
                  _createVNode(_component_VCardTitle, null, {
                    default: _withCtx(() => [...(_cache[22] || (_cache[22] = [
                      _createTextVNode("选择上传目标目录", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }),
              _createVNode(_component_VCardText, null, {
                default: _withCtx(() => [
                  _createElementVNode("div", _hoisted_5, [
                    (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(folderBreadcrumb.value, (crumb, i) => {
                      return (_openBlock(), _createElementBlock(_Fragment, {
                        key: crumb.fid
                      }, [
                        (i > 0)
                          ? (_openBlock(), _createElementBlock("span", _hoisted_6, "/"))
                          : _createCommentVNode("", true),
                        _createVNode(_component_VChip, {
                          size: "small",
                          color: i === folderBreadcrumb.value.length - 1 ? 'primary' : 'default',
                          variant: "tonal",
                          onClick: $event => (gotoBreadcrumb(i))
                        }, {
                          default: _withCtx(() => [
                            _createTextVNode(_toDisplayString(crumb.name), 1)
                          ]),
                          _: 2
                        }, 1032, ["color", "onClick"])
                      ], 64))
                    }), 128))
                  ]),
                  _createVNode(_component_VBtn, {
                    block: "",
                    variant: "tonal",
                    color: "primary",
                    class: "mb-3",
                    onClick: selectCurrentFolder
                  }, {
                    default: _withCtx(() => [...(_cache[23] || (_cache[23] = [
                      _createTextVNode(" 选择当前目录作为上传目标 ", -1)
                    ]))]),
                    _: 1
                  }),
                  (folderLoading.value)
                    ? (_openBlock(), _createBlock(_component_VProgressLinear, {
                        key: 0,
                        indeterminate: "",
                        color: "primary",
                        class: "mb-2"
                      }))
                    : _createCommentVNode("", true),
                  (!folderLoading.value)
                    ? (_openBlock(), _createBlock(_component_VList, {
                        key: 1,
                        density: "compact",
                        "max-height": "360",
                        class: "overflow-y-auto"
                      }, {
                        default: _withCtx(() => [
                          (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(folderItems.value, (item) => {
                            return (_openBlock(), _createBlock(_component_VListItem, {
                              key: item.fid
                            }, {
                              prepend: _withCtx(() => [
                                _createVNode(_component_VIcon, { icon: "mdi-folder-outline" })
                              ]),
                              append: _withCtx(() => [
                                _createVNode(_component_VBtn, {
                                  size: "small",
                                  variant: "text",
                                  color: "primary",
                                  onClick: $event => (selectFolder(item))
                                }, {
                                  default: _withCtx(() => [...(_cache[24] || (_cache[24] = [
                                    _createTextVNode("选择", -1)
                                  ]))]),
                                  _: 1
                                }, 8, ["onClick"]),
                                _createVNode(_component_VBtn, {
                                  size: "small",
                                  variant: "text",
                                  onClick: $event => (enterFolder(item))
                                }, {
                                  default: _withCtx(() => [...(_cache[25] || (_cache[25] = [
                                    _createTextVNode("进入", -1)
                                  ]))]),
                                  _: 1
                                }, 8, ["onClick"])
                              ]),
                              default: _withCtx(() => [
                                _createVNode(_component_VListItemTitle, null, {
                                  default: _withCtx(() => [
                                    _createTextVNode(_toDisplayString(item.name), 1)
                                  ]),
                                  _: 2
                                }, 1024)
                              ]),
                              _: 2
                            }, 1024))
                          }), 128)),
                          (!folderItems.value.length)
                            ? (_openBlock(), _createBlock(_component_VListItem, { key: 0 }, {
                                default: _withCtx(() => [
                                  _createVNode(_component_VListItemTitle, { class: "text-caption text-medium-emphasis" }, {
                                    default: _withCtx(() => [...(_cache[26] || (_cache[26] = [
                                      _createTextVNode("此目录下没有子文件夹", -1)
                                    ]))]),
                                    _: 1
                                  })
                                ]),
                                _: 1
                              }))
                            : _createCommentVNode("", true)
                        ]),
                        _: 1
                      }))
                    : _createCommentVNode("", true)
                ]),
                _: 1
              })
            ]),
            _: 1
          })
        ]),
        _: 1
      }, 8, ["modelValue"])
    ]),
    _: 1
  }))
}
}

};

export { _sfc_main as default };
