<template>
  <div class="app-shell" :class="{ collapsed, 'menu-open': menuOpen }" @keydown.esc="menuOpen = false">
    <button v-if="menuOpen" class="shade" aria-label="关闭导航" @click="menuOpen = false"></button>
    <aside id="navigation" aria-label="侧边栏" :inert="narrow ? !menuOpen : collapsed">
      <button class="brand" @click="openHall" aria-label="拾光小站 HoodHub 首页">
        <img src="/xiaoshi.svg" width="40" height="40" alt="">
        <span class="wordmark">拾光小站<small lang="en">HoodHub</small></span>
      </button>
      <button class="primary new-chat" :disabled="busy" @click="clearConversation">
        <AppIcon name="plus"/>新建对话
      </button>
      <nav aria-label="主导航">
        <button v-for="view in views" :key="view.id" :aria-current="activeView === view.id && !(view.id === 'chat' && messages.length) ? 'page' : undefined" @click="view.id === 'chat' ? openHall() : go(view.id)">
          <AppIcon :name="view.icon"/>{{ view.label }}
        </button>
      </nav>
      <div class="history-heading"><AppIcon name="history"/>最近对话</div>
      <div class="history-list">
        <p v-if="!history.length">暂无对话记录</p>
        <div v-for="entry in history" :key="entry.id" :class="{ selected: settings.conversationId === entry.id && activeView === 'chat' }">
          <button :title="entry.title" :disabled="busy" @click="restore(entry)"><AppIcon name="chat"/><span>{{ entry.title }}</span></button>
          <button class="remove" :disabled="busy" title="从本页移除" :aria-label="'移除对话 ' + entry.title" @click="forget(entry.id)"><AppIcon name="close"/></button>
        </div>
      </div>
      <button class="profile" aria-label="连接配置" @click="openConnection">
        <span class="avatar"><AppIcon name="user"/></span>
        <span><strong>{{ settings.userId || '访客' }}</strong><small>校园用户</small></span>
        <AppIcon name="settings"/>
      </button>
    </aside>

    <main :inert="menuOpen">
      <header class="topbar">
        <div>
          <button class="icon-button" aria-controls="navigation" :aria-expanded="narrow ? menuOpen : !collapsed" aria-label="切换导航" @click="toggleMenu">
            <AppIcon :name="narrow ? 'menu' : 'sidebar'"/>
          </button>
          <span class="divider"></span>
          <strong v-if="narrow" class="wordmark">拾光小站<small lang="en">HoodHub</small></strong>
          <strong v-else>{{ activeView === 'chat' && messages.length ? '智能客服' : currentView.label }}</strong>
        </div>
        <div>
          <button class="connection-status" @click="openConnection" title="查看连接配置">
            <i :class="{ online: healthOk }"></i>{{ healthOk ? '服务在线' : healthLabel === '未检查' ? '连接中' : '服务离线' }}
          </button>
          <span class="divider"></span>
          <button class="runtime-button" @click="inspect()" aria-label="运行详情"><AppIcon name="activity"/><span>运行详情</span></button>
          <button v-if="narrow && messages.length" class="icon-button" :disabled="busy" aria-label="新建对话" @click="clearConversation"><AppIcon name="compose"/></button>
        </div>
      </header>
      <div class="workspace" ref="workspace">
        <section v-show="activeView === 'chat'" class="chat-page" :class="{ chatting: messages.length }" aria-label="客服对话">
          <div v-if="messages.length" class="message-scroll" ref="messageList">
            <ChatMessages :messages="messages" :waiting="action === 'chat'" :busy="busy" @inspect="inspect" @copy="copyMessage" @retry="retry"/>
          </div>
          <div class="composer-area">
            <div v-if="!messages.length" class="welcome">
              <img class="campus" src="/campus.webp" alt="" fetchpriority="high"/>
              <div>
                <h1>同学你好，我是<span>小拾</span><svg viewBox="0 0 44 40" fill="currentColor" aria-hidden="true"><path d="M17 6Q19 21 32 23 19 25 17 39 15 25 2 23 15 21 17 6Z"/><path opacity=".55" d="M33 0Q34 8 42 9 34 10 33 18 32 10 24 9 32 8 33 0Z"/></svg></h1>
                <p>你的校园二手交易助手，<wbr>有什么可以帮你？</p>
              </div>
            </div>
            <form class="composer" @submit.prevent="performAction('chat', sendMessage)">
              <textarea ref="composerInput" v-model="draft" rows="2" maxlength="12000" aria-label="客户问题"
                :placeholder="messages.length ? '继续向小拾提问…' : '输入你的问题，例如：如何发布闲置教材？'"
                @keydown.enter="handleEnter"></textarea>
              <div class="composer-bottom">
                <div class="shortcuts">
                  <button type="button" class="smart" @click="inspect()" title="查看客服分工和运行状态"><AppIcon name="spark"/>智能分流</button>
                  <button type="button" @click="usePrompt('请转人工客服，帮我整理需要核验的问题。')"><AppIcon name="headset"/>转人工</button>
                </div>
                <div class="send-controls">
                  <small>Enter 发送，Shift + Enter 换行</small>
                  <button type="submit" class="primary send" :disabled="busy || !draft.trim()" aria-label="发送">
                    <AppIcon :name="action === 'chat' ? 'refresh' : 'plane'" :class="{ spinning: action === 'chat' }"/>
                    {{ action === 'chat' ? '回复中' : '发送' }}
                  </button>
                </div>
              </div>
            </form>
            <p v-if="!messages.length && settings.conversationId" class="resume">将继续上次会话 <button class="link" @click="clearConversation">开启新对话</button></p>
          </div>
          <ServiceTopics v-if="!messages.length" @choose="usePrompt"/>
          <footer>内容由 AI 生成，仅供参考。交易规则以平台实际说明为准。</footer>
        </section>
        <KnowledgePage v-if="activeView === 'knowledge'" v-model:title="docTitle" v-model:content="docContent" v-model:query="searchQuery"
          :busy="busy" :action="action" :skills="skillsData" :count="knowledgeCount" :results="searchResults" :searched="searched"
          @search="performAction('search', searchKnowledge)" @add="performAction('import', submitKnowledge)"
          @upload="performAction('upload', handleUpload, $event)" @reload="performAction('skills', reloadSkillSet)"/>
        <EvaluationPage v-if="activeView === 'evaluation'" :backend="settings.backend" :busy="busy" :running="action === 'evaluation'"
          :progress="evalProgress" :report="evalData" @run="startEvaluation"/>
      </div>
    </main>
    <div v-if="toast" class="toast" role="status">{{ toast }}</div>
    <dialog ref="inspectorDialog" @click="closeOnBackdrop" aria-labelledby="inspector-title">
      <div class="row-heading">
        <h2 id="inspector-title">{{ inspected?.response ? '协作详情' : '运行详情' }}</h2>
        <button class="icon-button" aria-label="关闭运行详情" @click="inspectorDialog.close()"><AppIcon name="close"/></button>
      </div>
      <RequestInspector :last-response="inspected?.response" :last-trace="inspected?.trace"
        :busy="action === 'chat' && !inspected" :monitor-data="monitorData" @refresh="loadMonitor"/>
    </dialog>
    <ConnectionDialog ref="connectionDialog" :settings="settings" :status="statusText" @save="saveConnection" @refresh="checkHealth"/>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import {
  addKnowledge, createInitialSettings, reloadSkills, requestChat, requestHealth, requestKnowledgeStats,
  requestMonitor, requestSearch, requestToolTrace, requestSkills, runEvaluation as requestEvaluation,
  saveSettings, uploadKnowledge
} from './lib/backends.js'
import { createRequestState } from './lib/requestState.js'
import { chatError, closeOnBackdrop, historyKey, prioritizeTitleMatches, rememberChat } from './lib/campus.js'
import AppIcon from './components/AppIcon.vue'
import RequestInspector from './components/RequestInspector.vue'
import ConnectionDialog from './components/ConnectionDialog.vue'
import ServiceTopics from './components/ServiceTopics.vue'
import ChatMessages from './components/ChatMessages.vue'
import KnowledgePage from './components/KnowledgePage.vue'
import EvaluationPage from './components/EvaluationPage.vue'

const settings = reactive(createInitialSettings())
const requestState = createRequestState(settings)
const views = [
  { id: 'chat', label: '服务大厅', icon: 'grid' },
  { id: 'knowledge', label: '知识库', icon: 'book' },
  { id: 'evaluation', label: '评测中心', icon: 'chart' }
]
const activeView = ref('chat')
const currentView = computed(() => views.find(view => view.id === activeView.value))
const mobile = window.matchMedia('(max-width: 820px)')
const narrow = ref(mobile.matches)
const collapsed = ref(false)
const menuOpen = ref(false)
const workspace = ref(null)
const messages = ref([])
const history = ref([])
const draft = ref('')
const busy = ref(false)
const pendingAction = ref('')
const action = computed(() => busy.value ? pendingAction.value : '')
const healthOk = ref(false)
const healthLabel = ref('未检查')
const statusText = ref('')
const knowledgeCount = ref('—')
const searchQuery = ref('')
const searchResults = ref([])
const docTitle = ref('')
const docContent = ref('')
const messageList = ref(null)
const composerInput = ref(null)
const connectionDialog = ref(null)
const inspectorDialog = ref(null)
const inspected = ref(null)
const searched = ref(false)
const monitorData = ref({})
const skillsData = ref({})
const evalData = ref(null)
const evalProgress = ref('')
const toast = ref('')
let toastTimer
let messageSequence = 0

onMounted(() => {
  loadHistory()
  refreshConsole()
  mobile.addEventListener('change', resize)
})
onBeforeUnmount(() => {
  requestState.invalidate()
  clearTimeout(toastTimer)
  mobile.removeEventListener('change', resize)
})
watch(() => settings.conversationId, () => saveSettings(settings))

function resize() {
  narrow.value = mobile.matches
  menuOpen.value = false
}
function toggleMenu() {
  if (narrow.value) {
    menuOpen.value = !menuOpen.value
    nextTick(() => document.querySelector('aside .brand')?.focus())
  } else collapsed.value = !collapsed.value
}
function go(view) {
  menuOpen.value = false
  toast.value = ''
  activeView.value = view
  workspace.value.scrollTop = 0
  if (view === 'chat') scrollToEnd()
}
function openHall() {
  if (!busy.value && messages.value.length && !draft.value) clearConversation()
  else go('chat')
}
function openConnection() {
  menuOpen.value = false
  connectionDialog.value.open()
}
function saveConnection(config) {
  const { backend, endpoint, userId, pythonToken, conversationId } = config
  const changed = backend !== settings.backend || endpoint !== settings.endpoints[backend] || userId !== settings.userId
  if (changed || pythonToken !== settings.pythonToken || conversationId !== settings.conversationId) {
    requestState.invalidate()
    busy.value = false
    draft.value = docTitle.value = docContent.value = searchQuery.value = statusText.value = ''
    monitorData.value = {}
    skillsData.value = {}
    knowledgeCount.value = '—'
    searchResults.value = []
    searched.value = false
    evalData.value = inspected.value = null
    healthOk.value = false
    healthLabel.value = '未检查'
    Object.assign(settings, { backend, userId, pythonToken, conversationId: changed && conversationId === settings.conversationId ? '' : conversationId })
    settings.endpoints[backend] = endpoint
    saveSettings(settings)
    loadHistory()
  }
  refreshConsole()
  showToast('连接配置已保存')
}
function loadHistory() {
  try {
    history.value = JSON.parse(sessionStorage.getItem(historyKey(settings)) || '[]')
  } catch { history.value = [] }
  messages.value = history.value.find(item => item.id === settings.conversationId)?.messages.slice() || []
  scrollToEnd()
}
function saveHistory() {
  try { sessionStorage.setItem(historyKey(settings), JSON.stringify(history.value)) }
  catch { showToast('当前标签页无法保存对话记录') }
}
function restore(entry) {
  if (busy.value) return
  settings.conversationId = entry.id
  messages.value = entry.messages.slice()
  draft.value = ''
  go('chat')
}
function forget(id) {
  history.value = history.value.filter(entry => entry.id !== id)
  saveHistory()
  if (settings.conversationId === id) clearConversation()
  showToast('已从本页移除对话')
}
function clearConversation() {
  if (busy.value) return
  messages.value = []
  draft.value = ''
  inspected.value = null
  settings.conversationId = ''
  go('chat')
  nextTick(() => composerInput.value.focus({ preventScroll: true }))
}
function performAction(name, fn, ...args) {
  if (busy.value) return
  pendingAction.value = name
  return fn(...args)
}
function scrollToEnd() {
  nextTick(() => {
    if (messageList.value) messageList.value.scrollTop = messageList.value.scrollHeight
  })
}
function usePrompt(prompt) {
  draft.value = prompt
  nextTick(() => composerInput.value.focus())
}
function handleEnter(event) {
  if (event.isComposing || event.keyCode === 229 || event.shiftKey) return
  if (narrow.value && !event.ctrlKey && !event.metaKey) return
  event.preventDefault()
  performAction('chat', sendMessage)
}
async function inspect(item) {
  const target = item || (action.value !== 'chat' && messages.value.findLast(turn => turn.response))
  inspected.value = target || null
  inspectorDialog.value.showModal()
  if (target?.response?.requestId && !target.trace) {
    const request = requestState.begin('trace')
    const trace = await loadToolTrace(target.response.requestId, request)
    if (request.isCurrent()) target.trace = trace
  }
}
function retry(item) {
  if (busy.value) return
  if (messages.value.at(-1) === item && !draft.value.trim()) {
    messages.value.splice(-2)
    draft.value = item.question
    performAction('chat', sendMessage)
  } else usePrompt(item.question)
}
async function sendMessage() {
  const content = draft.value.trim()
  if (!content || busy.value) return
  const request = requestState.begin('action')
  messages.value.push({ id: createMessageId(), role: 'user', content })
  draft.value = ''
  busy.value = true
  scrollToEnd()
  try {
    const response = await requestChat(request.backend, request.settings, content)
    if (!request.isCurrent()) return
    if (!response.response || response.raw.status === 'failed') throw new Error('回复不可用')
    if (response.conversationId) settings.conversationId = response.conversationId
    response.partial = response.raw.status === 'partial'
    messages.value.push({ id: createMessageId(), role: 'assistant', content: response.response, response })
    history.value = rememberChat(history.value, settings.conversationId, messages.value)
    saveHistory()
    loadMonitor()
  } catch (error) {
    if (!request.isCurrent()) return
    messages.value.push({ id: createMessageId(), role: 'assistant', content: chatError(error), error: true, question: content })
  } finally {
    if (request.isCurrent()) {
      busy.value = false
      scrollToEnd()
    }
  }
}
function startEvaluation(body) {
  if (busy.value) return
  evalProgress.value = ''
  evalData.value = null
  performAction('evaluation', runEvaluation, body)
}
async function copyMessage(content) {
  try {
    await navigator.clipboard.writeText(content)
    showToast('回复已复制')
  } catch {
    showToast('复制失败，请手动选择回复文字')
  }
}

async function refreshConsole() {
  await Promise.allSettled([checkHealth(), loadStats(), loadMonitor(), loadSkills()])
}

async function checkHealth() {
  const request = requestState.begin('health')

  try {
    const data = await requestHealth(request.backend, request.settings)
    if (!request.isCurrent()) return
    healthOk.value = data.status === 'ok'
    healthLabel.value = data.status || 'ok'
    statusText.value = JSON.stringify(data, null, 2)
  } catch (error) {
    if (!request.isCurrent()) return
    // 健康检查只更新状态，保留用户选择的后端。
    healthOk.value = false
    healthLabel.value = '不可用'
    statusText.value = error.message
  }
}

async function loadStats() {
  const request = requestState.begin('stats')
  try {
    const data = await requestKnowledgeStats(request.backend, request.settings)
    if (!request.isCurrent()) return
    knowledgeCount.value = data.total_chunks ?? data.totalChunks ?? '-'
  } catch {
    if (request.isCurrent()) knowledgeCount.value = '-'
  }
}

async function loadMonitor() {
  const request = requestState.begin('monitor')
  try {
    const data = await requestMonitor(request.backend, request.settings)
    if (request.isCurrent()) monitorData.value = { ...data, loaded: true }
  } catch {
    if (request.isCurrent()) monitorData.value = { agent_stats: {}, tool_stats: {}, active_alerts: [], suggestions: [] }
  }
}

async function loadSkills() {
  const request = requestState.begin('skills')
  try {
    const data = await requestSkills(request.backend, request.settings)
    if (request.isCurrent()) skillsData.value = data
  } catch {
    if (request.isCurrent()) skillsData.value = { count: 0, skills: [], errors: [] }
  }
}

async function reloadSkillSet() {
  const request = requestState.begin('action')
  busy.value = true
  try {
    const data = await reloadSkills(request.backend, request.settings)
    if (!request.isCurrent()) return
    skillsData.value = data
    showToast('客服规则已重新加载')
  } catch (error) {
    if (!request.isCurrent()) return
    statusText.value = error.message
    showToast('客服规则加载失败')
  } finally { if (request.isCurrent()) busy.value = false }
}

async function searchKnowledge() {
  if (!searchQuery.value.trim() || busy.value) return
  const request = requestState.begin('action')
  searchResults.value = []
  searched.value = false
  busy.value = true
  try {
    const query = searchQuery.value.trim()
    const data = await requestSearch(request.backend, request.settings, query, 5)
    if (!request.isCurrent()) return
    searchResults.value = prioritizeTitleMatches(data.results || [], query)
    searched.value = true
  } catch (error) {
    if (!request.isCurrent()) return
    statusText.value = error.message
    showToast('检索失败，请检查连接')
  } finally { if (request.isCurrent()) busy.value = false }
}

async function submitKnowledge() {
  if (!docTitle.value.trim() || !docContent.value.trim() || busy.value) return
  const request = requestState.begin('action')
  busy.value = true
  try {
    const data = await addKnowledge(request.backend, request.settings, [{ title: docTitle.value.trim(), content: docContent.value.trim() }])
    if (!request.isCurrent()) return
    statusText.value = JSON.stringify(data, null, 2)
    await loadStats()
    if (!request.isCurrent()) return
    docTitle.value = docContent.value = ''
    showToast('文档已添加')
  } catch (error) {
    if (!request.isCurrent()) return
    statusText.value = error.message
    showToast('文档导入失败')
  } finally { if (request.isCurrent()) busy.value = false }
}

async function handleUpload(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  if (!file || busy.value) return
  if (file.size > 10 * 1024 * 1024) { showToast('文件不能超过 10 MB'); return }
  const request = requestState.begin('action')
  busy.value = true
  try {
    const data = await uploadKnowledge(request.backend, request.settings, file)
    if (!request.isCurrent()) return
    statusText.value = JSON.stringify(data, null, 2)
    await loadStats()
    if (!request.isCurrent()) return
    showToast(`${file.name} 导入成功`)
  } catch (error) {
    if (!request.isCurrent()) return
    statusText.value = error.message
    showToast('文件导入失败')
  } finally { if (request.isCurrent()) busy.value = false }
}

async function runEvaluation(body = null) {
  const request = requestState.begin('action')
  busy.value = true
  try {
    const data = await requestEvaluation(request.backend, request.settings, body, {
      isCurrent: request.isCurrent,
      onProgress: job => {
        if (request.isCurrent()) evalProgress.value = `${job.status === 'queued' ? '排队中' : '运行中'}，已完成 ${job.completed}/${job.total} 组`
      }
    })
    if (!request.isCurrent()) return
    evalData.value = data
    showToast(data.status === 'failed' ? '评测执行失败，请查看结果' : data.status === 'partial' ? '评测部分完成，请查看失败原因' : '评测完成')
  } catch (error) {
    if (!request.isCurrent()) return
    statusText.value = error.message
    showToast('评测运行失败')
  } finally { if (request.isCurrent()) busy.value = false }
}

async function loadToolTrace(requestId, request = requestState.begin('trace')) {
  try {
    return await requestToolTrace(request.backend, request.settings, requestId)
  } catch {
    return null
  }
}

function createMessageId() {
  messageSequence += 1
  return `message-${Date.now()}-${messageSequence}`
}

function showToast(message) {
  toast.value = message
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => { toast.value = '' }, 2600)
}
</script>
