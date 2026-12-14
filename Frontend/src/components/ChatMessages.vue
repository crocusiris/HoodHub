<template>
  <div class="messages" role="log" aria-label="对话消息" aria-live="polite" :aria-busy="waiting">
    <article v-for="item in messages" :key="item.id" :class="['message', item.role, { 'message-error': item.error }]">
      <p v-if="item.role === 'user'" class="user-bubble">{{ item.content }}</p>
      <template v-else>
        <img width="34" height="34" src="/hoodhub.svg" alt="">
        <div class="message-content">
          <div class="message-meta">
            <strong>HoodHub</strong>
            <template v-if="item.response">
              <small>{{ agentName(item.response.primaryAgent || item.response.agentType) }}</small>
              <small v-if="item.response.supportingAgents?.length">{{ item.response.supportingAgents.map(agentName).join('、') }}协作</small>
              <small v-if="item.response.knowledgeUsed">已参考知识库</small>
              <small v-if="item.response.escalated">建议人工核验</small>
              <small v-if="item.response.partial" class="danger">部分服务异常</small>
            </template>
          </div>
          <p class="answer"><template v-for="(part, i) in item.content.split(/(\*\*[^*]+\*\*)/g)" :key="i"><strong v-if="i % 2">{{ part.slice(2, -2) }}</strong><template v-else>{{ part }}</template></template></p>
          <div class="message-tools">
            <button v-if="item.error" class="link" :disabled="busy" @click="$emit('retry', item)">
              <AppIcon name="refresh"/>重新发送
            </button>
            <template v-else>
              <button class="link" @click="$emit('inspect', item)"><AppIcon name="route"/>协作详情</button>
              <button class="icon-button" title="复制回复" aria-label="复制回复" @click="$emit('copy', item.content)"><AppIcon name="copy"/></button>
            </template>
          </div>
        </div>
      </template>
    </article>
    <div v-if="waiting" class="thinking" role="status">
      <img width="34" height="34" src="/hoodhub.svg" alt="">
      <span>{{ elapsed >= 15 ? '正在整理回复，请稍候' : '正在分析问题' }}</span>
      <i></i><i></i><i></i><span aria-hidden="true">{{ elapsed }} 秒</span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { agentName } from '../lib/campus'
import AppIcon from './AppIcon.vue'
const props = defineProps({ messages: Array, waiting: Boolean, busy: Boolean })
defineEmits(['copy', 'inspect', 'retry'])
const elapsed = ref(0)
watch(() => props.waiting, (waiting, _, onCleanup) => {
  if (!waiting) return
  elapsed.value = 0
  const start = Date.now()
  const timer = setInterval(() => { elapsed.value = Math.floor((Date.now() - start) / 1000) }, 1000)
  onCleanup(() => clearInterval(timer))
}, { immediate: true })
</script>
