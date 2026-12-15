import { importShared } from './__federation_fn_import-JrT3xvdd.js';

const {createTextVNode:_createTextVNode,resolveComponent:_resolveComponent,withCtx:_withCtx,createVNode:_createVNode,openBlock:_openBlock,createBlock:_createBlock,createCommentVNode:_createCommentVNode,toDisplayString:_toDisplayString,createElementVNode:_createElementVNode,Fragment:_Fragment,createElementBlock:_createElementBlock,renderList:_renderList} = await importShared('vue');


const _hoisted_1 = { class: "text-h6" };
const _hoisted_2 = { class: "text-h6" };
const _hoisted_3 = { class: "text-h6" };
const _hoisted_4 = { class: "text-caption mt-1 text-medium-emphasis" };
const _hoisted_5 = { class: "d-flex align-center ga-2 mb-3" };
const _hoisted_6 = {
  key: 0,
  class: "text-caption"
};
const _hoisted_7 = {
  class: "d-flex align-center mb-3",
  style: {"gap":"4px","flex-wrap":"wrap"}
};
const _hoisted_8 = {
  key: 0,
  class: "text-caption"
};
const _hoisted_9 = { key: 0 };

const {computed,onMounted,ref} = await importShared('vue');



const _sfc_main = {
  __name: 'Page',
  props: {
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'Kkpan' },
  show_switch: { type: Boolean, default: true },
},
  emits: ['close', 'switch'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;

const base = computed(() => `plugin/${props.pluginId || 'Kkpan'}`);

const account = ref(null);
const sync = ref({ uploaded_count: 0, scanning: false });
const testMsg = ref('');
const tab = ref('account');

const files = ref([]);
const filesParent = ref('0');
const filesBreadcrumb = ref([{ fid: '0', name: '网盘根目录' }]);
const filesLoading = ref(false);

function unwrap(res) {
  if (res && typeof res === 'object' && 'success' in res) {
    if (!res.success) throw new Error(res.message || '请求失败')
    return res.data
  }
  return res
}

function fmtBytes(n) {
  n = Number(n || 0);
  if (!n) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB'];
  let i = 0;
  while (n >= 1024 && i < units.length - 1) { n /= 1024; i++; }
  return `${n.toFixed(i === 0 ? 0 : 1)} ${units[i]}`
}

function memberLabel(t) {
  const m = String(t || '').toUpperCase();
  if (m.includes('SUPER') || m.includes('VIP')) return '超级会员'
  if (m.includes('NORMAL') || m.includes('FREE')) return '普通用户'
  if (m) return t
  return '未知'
}

async function loadAccount() {
  try {
    account.value = unwrap(await props.api.get(`${base.value}/account`));
  } catch (e) {
    account.value = { connected: false, error: e?.message || '获取失败' };
  }
}

async function loadSync() {
  try {
    sync.value = unwrap(await props.api.get(`${base.value}/sync/status`)) || sync.value;
  } catch (e) { /* ignore */ }
}

async function testConnection() {
  testMsg.value = '';
  try {
    const res = await props.api.get(`${base.value}/test`);
    testMsg.value = res?.success ? '连接成功' : (res?.message || '连接失败');
  } catch (e) {
    testMsg.value = e?.message || '连接失败';
  }
}

async function triggerScan() {
  try {
    const res = await props.api.post(`${base.value}/scan`, {});
    testMsg.value = res?.message || '已提交扫描任务';
    setTimeout(loadSync, 1500);
  } catch (e) {
    testMsg.value = e?.message || '触发失败';
  }
}

async function loadFiles(fid) {
  filesLoading.value = true;
  try {
    const data = unwrap(await props.api.get(`${base.value}/files`, { params: { parent_id: fid } }));
    filesParent.value = data.parent_id || fid;
    files.value = data.items || [];
  } catch (e) {
    files.value = [];
  } finally {
    filesLoading.value = false;
  }
}

async function enterDir(item) {
  filesBreadcrumb.value = [...filesBreadcrumb.value, { fid: item.fid, name: item.name }];
  await loadFiles(item.fid);
}

async function gotoCrumb(i) {
  filesBreadcrumb.value = filesBreadcrumb.value.slice(0, i + 1);
  await loadFiles(filesBreadcrumb.value[i].fid);
}

function switchTab() {
  emit('switch');
}

onMounted(async () => {
  await loadAccount();
  await loadSync();
  if (tab.value === 'files') await loadFiles('0');
});

return (_ctx, _cache) => {
  const _component_VCardTitle = _resolveComponent("VCardTitle");
  const _component_VBtn = _resolveComponent("VBtn");
  const _component_VCardItem = _resolveComponent("VCardItem");
  const _component_VTab = _resolveComponent("VTab");
  const _component_VTabs = _resolveComponent("VTabs");
  const _component_VCardText = _resolveComponent("VCardText");
  const _component_VCard = _resolveComponent("VCard");
  const _component_VAlert = _resolveComponent("VAlert");
  const _component_VCol = _resolveComponent("VCol");
  const _component_VRow = _resolveComponent("VRow");
  const _component_VProgressLinear = _resolveComponent("VProgressLinear");
  const _component_VChip = _resolveComponent("VChip");
  const _component_VIcon = _resolveComponent("VIcon");
  const _component_VListItemTitle = _resolveComponent("VListItemTitle");
  const _component_VListItem = _resolveComponent("VListItem");
  const _component_VList = _resolveComponent("VList");

  return (_openBlock(), _createElementBlock("div", null, [
    _createVNode(_component_VCard, { class: "mb-4" }, {
      default: _withCtx(() => [
        _createVNode(_component_VCardItem, null, {
          append: _withCtx(() => [
            (__props.show_switch)
              ? (_openBlock(), _createBlock(_component_VBtn, {
                  key: 0,
                  icon: "mdi-cog-outline",
                  variant: "text",
                  size: "small",
                  onClick: switchTab
                }))
              : _createCommentVNode("", true),
            _createVNode(_component_VBtn, {
              icon: "mdi-close",
              variant: "text",
              size: "small",
              onClick: _cache[0] || (_cache[0] = $event => (emit('close')))
            })
          ]),
          default: _withCtx(() => [
            _createVNode(_component_VCardTitle, null, {
              default: _withCtx(() => [...(_cache[2] || (_cache[2] = [
                _createTextVNode("夸克网盘同步", -1)
              ]))]),
              _: 1
            })
          ]),
          _: 1
        }),
        _createVNode(_component_VCardText, null, {
          default: _withCtx(() => [
            _createVNode(_component_VTabs, {
              modelValue: tab.value,
              "onUpdate:modelValue": _cache[1] || (_cache[1] = $event => ((tab).value = $event))
            }, {
              default: _withCtx(() => [
                _createVNode(_component_VTab, { value: "account" }, {
                  default: _withCtx(() => [...(_cache[3] || (_cache[3] = [
                    _createTextVNode("账号与同步", -1)
                  ]))]),
                  _: 1
                }),
                _createVNode(_component_VTab, { value: "files" }, {
                  default: _withCtx(() => [...(_cache[4] || (_cache[4] = [
                    _createTextVNode("文件浏览", -1)
                  ]))]),
                  _: 1
                })
              ]),
              _: 1
            }, 8, ["modelValue"])
          ]),
          _: 1
        })
      ]),
      _: 1
    }),
    (tab.value === 'account')
      ? (_openBlock(), _createElementBlock(_Fragment, { key: 0 }, [
          _createVNode(_component_VCard, { class: "mb-4" }, {
            default: _withCtx(() => [
              _createVNode(_component_VCardItem, null, {
                default: _withCtx(() => [
                  _createVNode(_component_VCardTitle, null, {
                    default: _withCtx(() => [...(_cache[5] || (_cache[5] = [
                      _createTextVNode("账号状态", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }),
              (account.value)
                ? (_openBlock(), _createBlock(_component_VCardText, { key: 0 }, {
                    default: _withCtx(() => [
                      (!account.value.connected)
                        ? (_openBlock(), _createBlock(_component_VAlert, {
                            key: 0,
                            type: account.value.error ? 'error' : 'warning',
                            variant: "tonal",
                            class: "mb-3"
                          }, {
                            default: _withCtx(() => [
                              _createTextVNode(_toDisplayString(account.value.error || '未连接：请先到「设置」里扫码登录或填写 Cookie'), 1)
                            ]),
                            _: 1
                          }, 8, ["type"]))
                        : _createCommentVNode("", true),
                      (account.value.connected)
                        ? (_openBlock(), _createBlock(_component_VRow, { key: 1 }, {
                            default: _withCtx(() => [
                              _createVNode(_component_VCol, {
                                cols: "12",
                                md: "4"
                              }, {
                                default: _withCtx(() => [
                                  _cache[6] || (_cache[6] = _createElementVNode("div", { class: "text-caption text-medium-emphasis" }, "会员类型", -1)),
                                  _createElementVNode("div", _hoisted_1, _toDisplayString(memberLabel(account.value.member_type)), 1)
                                ]),
                                _: 1
                              }),
                              _createVNode(_component_VCol, {
                                cols: "12",
                                md: "4"
                              }, {
                                default: _withCtx(() => [
                                  _cache[7] || (_cache[7] = _createElementVNode("div", { class: "text-caption text-medium-emphasis" }, "已用空间", -1)),
                                  _createElementVNode("div", _hoisted_2, _toDisplayString(fmtBytes(account.value.space_used)), 1)
                                ]),
                                _: 1
                              }),
                              _createVNode(_component_VCol, {
                                cols: "12",
                                md: "4"
                              }, {
                                default: _withCtx(() => [
                                  _cache[8] || (_cache[8] = _createElementVNode("div", { class: "text-caption text-medium-emphasis" }, "总空间", -1)),
                                  _createElementVNode("div", _hoisted_3, _toDisplayString(fmtBytes(account.value.space_total)), 1)
                                ]),
                                _: 1
                              })
                            ]),
                            _: 1
                          }))
                        : _createCommentVNode("", true),
                      (account.value.connected && account.value.space_total)
                        ? (_openBlock(), _createElementBlock(_Fragment, { key: 2 }, [
                            _createVNode(_component_VProgressLinear, {
                              "model-value": account.value.space_total ? (account.value.space_used / account.value.space_total) * 100 : 0,
                              color: "primary",
                              height: "10",
                              rounded: "",
                              class: "mt-3"
                            }, null, 8, ["model-value"]),
                            _createElementVNode("div", _hoisted_4, " 剩余 " + _toDisplayString(fmtBytes(account.value.space_free)), 1)
                          ], 64))
                        : _createCommentVNode("", true)
                    ]),
                    _: 1
                  }))
                : _createCommentVNode("", true)
            ]),
            _: 1
          }),
          _createVNode(_component_VCard, null, {
            default: _withCtx(() => [
              _createVNode(_component_VCardItem, null, {
                default: _withCtx(() => [
                  _createVNode(_component_VCardTitle, null, {
                    default: _withCtx(() => [...(_cache[9] || (_cache[9] = [
                      _createTextVNode("同步", -1)
                    ]))]),
                    _: 1
                  })
                ]),
                _: 1
              }),
              _createVNode(_component_VCardText, null, {
                default: _withCtx(() => [
                  _createElementVNode("div", _hoisted_5, [
                    _createVNode(_component_VBtn, {
                      color: "primary",
                      variant: "tonal",
                      "prepend-icon": "mdi-cloud-upload-outline",
                      loading: sync.value.scanning,
                      onClick: triggerScan
                    }, {
                      default: _withCtx(() => [...(_cache[10] || (_cache[10] = [
                        _createTextVNode(" 立即同步 ", -1)
                      ]))]),
                      _: 1
                    }, 8, ["loading"]),
                    _createVNode(_component_VBtn, {
                      variant: "text",
                      "prepend-icon": "mdi-check-network-outline",
                      onClick: testConnection
                    }, {
                      default: _withCtx(() => [...(_cache[11] || (_cache[11] = [
                        _createTextVNode("测试连接", -1)
                      ]))]),
                      _: 1
                    }),
                    (testMsg.value)
                      ? (_openBlock(), _createElementBlock("span", _hoisted_6, _toDisplayString(testMsg.value), 1))
                      : _createCommentVNode("", true)
                  ]),
                  _createVNode(_component_VAlert, {
                    type: "info",
                    variant: "tonal",
                    density: "compact"
                  }, {
                    default: _withCtx(() => [
                      _createTextVNode(" 已同步文件数：" + _toDisplayString(sync.value.uploaded_count || 0) + " 个 ", 1)
                    ]),
                    _: 1
                  })
                ]),
                _: 1
              })
            ]),
            _: 1
          })
        ], 64))
      : (_openBlock(), _createBlock(_component_VCard, { key: 1 }, {
          default: _withCtx(() => [
            _createVNode(_component_VCardItem, null, {
              default: _withCtx(() => [
                _createVNode(_component_VCardTitle, null, {
                  default: _withCtx(() => [...(_cache[12] || (_cache[12] = [
                    _createTextVNode("夸克文件", -1)
                  ]))]),
                  _: 1
                })
              ]),
              _: 1
            }),
            _createVNode(_component_VCardText, null, {
              default: _withCtx(() => [
                _createElementVNode("div", _hoisted_7, [
                  (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(filesBreadcrumb.value, (crumb, i) => {
                    return (_openBlock(), _createElementBlock(_Fragment, {
                      key: crumb.fid
                    }, [
                      (i > 0)
                        ? (_openBlock(), _createElementBlock("span", _hoisted_8, "/"))
                        : _createCommentVNode("", true),
                      _createVNode(_component_VChip, {
                        size: "small",
                        color: i === filesBreadcrumb.value.length - 1 ? 'primary' : 'default',
                        variant: "tonal",
                        onClick: $event => (gotoCrumb(i))
                      }, {
                        default: _withCtx(() => [
                          _createTextVNode(_toDisplayString(crumb.name), 1)
                        ]),
                        _: 2
                      }, 1032, ["color", "onClick"])
                    ], 64))
                  }), 128))
                ]),
                (filesLoading.value)
                  ? (_openBlock(), _createBlock(_component_VProgressLinear, {
                      key: 0,
                      indeterminate: "",
                      color: "primary",
                      class: "mb-2"
                    }))
                  : _createCommentVNode("", true),
                _createVNode(_component_VList, {
                  density: "compact",
                  "max-height": "480",
                  class: "overflow-y-auto"
                }, {
                  default: _withCtx(() => [
                    (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(files.value, (item) => {
                      return (_openBlock(), _createBlock(_component_VListItem, {
                        key: item.fid
                      }, {
                        prepend: _withCtx(() => [
                          _createVNode(_component_VIcon, {
                            icon: item.is_dir ? 'mdi-folder-outline' : 'mdi-file-video-outline'
                          }, null, 8, ["icon"])
                        ]),
                        subtitle: _withCtx(() => [
                          (!item.is_dir)
                            ? (_openBlock(), _createElementBlock("span", _hoisted_9, _toDisplayString(fmtBytes(item.size)), 1))
                            : _createCommentVNode("", true)
                        ]),
                        append: _withCtx(() => [
                          (item.is_dir)
                            ? (_openBlock(), _createBlock(_component_VBtn, {
                                key: 0,
                                size: "small",
                                variant: "text",
                                onClick: $event => (enterDir(item))
                              }, {
                                default: _withCtx(() => [...(_cache[13] || (_cache[13] = [
                                  _createTextVNode("进入", -1)
                                ]))]),
                                _: 1
                              }, 8, ["onClick"]))
                            : _createCommentVNode("", true)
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
                    (!filesLoading.value && !files.value.length)
                      ? (_openBlock(), _createBlock(_component_VListItem, { key: 0 }, {
                          default: _withCtx(() => [
                            _createVNode(_component_VListItemTitle, { class: "text-caption text-medium-emphasis" }, {
                              default: _withCtx(() => [...(_cache[14] || (_cache[14] = [
                                _createTextVNode("此目录为空", -1)
                              ]))]),
                              _: 1
                            })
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
        }))
  ]))
}
}

};

export { _sfc_main as default };
