<template>
  <section class="topics">
    <h2>业务导航</h2>
    <div class="category-grid">
      <button v-for="topic in categories" :key="topic.id" class="category" :class="topic.id" @click="openTopic(topic)">
        <span class="topic-art" aria-hidden="true"></span>
        <span><strong>{{ topic.name }}</strong><small>{{ topic.hint }}</small></span>
        <AppIcon name="chevron"/>
      </button>
    </div>
  </section>
  <section class="panel popular">
    <div class="row-heading">
      <h2>热门问题</h2>
      <button class="link" @click="batch = (batch + 1) % popularQuestions.length">
        <AppIcon name="refresh"/>换一批
      </button>
    </div>
    <div class="question-grid" aria-live="polite">
      <button v-for="question in popularQuestions[batch]" :key="question" class="question" @click="$emit('choose', question)">
        <AppIcon name="help"/><span>{{ question }}</span><AppIcon name="chevron"/>
      </button>
    </div>
  </section>
  <dialog ref="dialog" aria-labelledby="topic-title" @click.self="closeOnBackdrop">
    <div class="row-heading">
      <h2 id="topic-title">{{ selected.name }}</h2>
      <button aria-label="关闭业务导航" class="icon-button" @click="dialog.close()"><AppIcon name="close"/></button>
    </div>
    <p class="muted">选一个问题，补充具体情况后发给小拾。</p>
    <button v-for="question in selected.questions" :key="question" class="question" @click="dialog.close(); $emit('choose', question)">
      <AppIcon name="help"/><span>{{ question }}</span><AppIcon name="chevron"/>
    </button>
  </dialog>
</template>

<script setup>
import { ref } from 'vue'
import AppIcon from './AppIcon.vue'
import { categories, popularQuestions, closeOnBackdrop } from '../lib/campus.js'
defineEmits(['choose'])
const batch = ref(0)
const dialog = ref(null)
const selected = ref(categories[0])
function openTopic(topic) {
  selected.value = topic
  dialog.value.showModal()
}
</script>
