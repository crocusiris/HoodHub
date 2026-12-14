<template>
  <dialog ref="dialog" @click="closeOnBackdrop" aria-labelledby="connection-title">
    <div class="row-heading">
      <h2 id="connection-title">连接配置</h2>
      <button class="icon-button" aria-label="关闭连接配置" @click="dialog.close()"><AppIcon name="close"/></button>
    </div>
    <form class="fields" @submit.prevent="save">
      <div class="backend-tabs" aria-label="选择后端">
        <button v-for="(label, id) in {python: 'Python', java: 'Java'}" :key="id" type="button"
          :aria-pressed="draft.backend === id" @click="selectBackend(id)">{{ label }}</button>
      </div>
      <label>服务地址<input v-model="draft.endpoint" required placeholder="/api/python 或 http://localhost:8000"/></label>
      <label>用户 ID<input v-model="draft.userId" placeholder="u1001" required/></label>
      <label>会话 ID<input v-model="draft.conversationId" placeholder="留空以开始新对话"/></label>
      <label v-if="draft.backend === 'python'">API 访问令牌（仅本页保存）<input v-model="draft.pythonToken" type="password" autocomplete="off" placeholder="启用鉴权时填写"/></label>
      <small>更换服务或用户后将开始新对话，未发送的内容会清空。</small>
      <p v-if="error" role="alert" class="danger">{{ error }}</p>
      <div class="row-heading">
        <a class="link" :href="docsUrl" target="_blank" rel="noreferrer">当前 API 文档<AppIcon name="northeast"/></a>
        <button type="button" class="link" @click="$emit('refresh')"><AppIcon name="refresh"/>检查当前连接</button>
      </div>
      <details v-if="status"><summary>当前服务详情</summary><pre>{{ status }}</pre></details>
      <div class="actions">
        <button type="button" class="secondary" @click="dialog.close()">取消</button>
        <button type="submit" class="primary">保存配置</button>
      </div>
    </form>
  </dialog>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { closeOnBackdrop } from '../lib/campus.js'
import AppIcon from './AppIcon.vue'

const props = defineProps({ settings: Object, status: String })
const emit = defineEmits(['save', 'refresh'])
const dialog = ref(null)
const draft = reactive({})
const error = ref('')
const docsUrl = computed(() => {
  const { backend, endpoints } = props.settings
  const runtime = window.__ECHOMIND_CONFIG__
  if (backend === 'python' && endpoints.python === runtime?.pythonApiUrl && runtime.pythonDocsUrl) {
    return runtime.pythonDocsUrl
  }
  return endpoints[backend] + '/docs'
})
function open() {
  const { backend, userId, conversationId, endpoints, pythonToken } = props.settings
  Object.assign(draft, { backend, userId, conversationId, endpoint: endpoints[backend], pythonToken })
  error.value = ''
  dialog.value.showModal()
}
function selectBackend(id) {
  if (draft.backend === id) return
  draft.backend = id
  draft.endpoint = props.settings.endpoints[id]
  draft.conversationId = id === props.settings.backend ? props.settings.conversationId : ''
}
function save() {
  const endpoint = draft.endpoint.trim().replace(/\/+$/, '')
  const userId = draft.userId.trim()
  if (!userId || !/^(?:\/(?!\/)|https?:\/\/)[^\s]+$/i.test(endpoint)) {
    error.value = '请填写用户 ID 和有效的代理路径或 HTTP 服务地址。'
    return
  }
  emit('save', { ...draft, endpoint, userId, conversationId: draft.conversationId.trim(), pythonToken: draft.pythonToken.trim() })
  dialog.value.close()
}
defineExpose({ open })
</script>
