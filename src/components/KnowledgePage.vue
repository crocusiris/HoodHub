<template>
  <section class="work-page">
    <div class="row-heading page-heading">
      <div><h1>交易知识库</h1><p>查找校园交易指南，维护小拾答疑用的资料。</p></div>
      <span class="chip"><AppIcon name="book"/>{{ count }} 个知识片段</span>
    </div>
    <div class="knowledge-layout">
      <section class="panel search-panel">
        <h2>搜索知识库</h2>
        <form class="search-form" @submit.prevent="$emit('search')">
          <input v-model="query" aria-label="检索问题" placeholder="搜教材发布、面交、退款等问题" type="search" />
          <button class="primary" :disabled="busy || !query.trim()"><AppIcon name="search"/>{{ action === 'search' ? '检索中' : '搜索' }}</button>
        </form>
        <div class="search-examples">
          <button v-for="label in ['发布闲置教材', '校内面交', '实物与描述不符']" :key="label" :disabled="busy" @click="query = label; $emit('search')">{{ label }}</button>
        </div>
        <div v-if="results.length" class="result-list" aria-live="polite">
          <article v-for="(item, index) in results" :key="item.id || index" class="result-item">
            <div class="row-heading">
              <strong>{{ item.title || '未命名文档' }}</strong>
              <small><span v-if="item.titleMatch" class="match">标题匹配</span>向量得分 {{ item.score ?? '—' }}</small>
            </div>
            <p>{{ item.content }}</p>
          </article>
        </div>
        <div v-else class="empty-state">
          <AppIcon name="book"/>
          <h3>{{ action === 'search' ? '正在查找相关资料…' : searched ? '没有找到匹配的资料' : '输入问题或选择上方主题' }}</h3>
          <p>{{ searched ? '换一个关键词试试。' : '这里会显示匹配的知识片段和相关度。' }}</p>
        </div>
      </section>
      <section class="panel">
        <h2>补充资料</h2>
        <form class="fields" @submit.prevent="$emit('add')">
          <label>文档标题<input v-model="title" required placeholder="例如 校内面交指南"/></label>
          <label>正文<textarea v-model="content" rows="6" required placeholder="输入交易说明或客服规范"></textarea></label>
          <div class="actions">
            <button class="primary" :disabled="busy || !title.trim() || !content.trim()"><AppIcon name="plus"/>{{ action === 'import' ? '添加中' : '添加文档' }}</button>
            <button type="button" class="secondary" :disabled="busy" @click="$refs.file.click()"><AppIcon name="upload"/>{{ action === 'upload' ? '导入中' : '导入文件' }}</button>
            <input hidden ref="file" type="file" accept=".txt,.md,.json" :disabled="busy" @change="$emit('upload', $event)"/>
          </div>
          <small>支持 TXT、Markdown、JSON，最大 10 MB。</small>
        </form>
      </section>
    </div>
    <section class="panel">
      <div class="row-heading">
        <h2>客服规则</h2>
        <button class="link" :disabled="busy" @click="$emit('reload')"><AppIcon name="refresh"/>重新加载</button>
      </div>
      <div v-for="skill in skills.skills" :key="skill.name" class="skill-item">
        <strong>{{ skill.name }}</strong><span>{{ skill.description }}</span><small>{{ skill.content_chars ?? '—' }} 字符</small>
      </div>
      <p v-if="!skills.skills?.length" class="muted">暂无已加载的规则，请检查服务连接或重新加载。</p>
      <p v-if="skills.errors?.length" class="danger">{{ skills.errors.length }} 条规则加载失败</p>
    </section>
  </section>
</template>

<script setup>
import AppIcon from './AppIcon.vue'
defineProps(['busy', 'action', 'skills', 'count', 'results', 'searched'])
defineEmits(['search', 'add', 'upload', 'reload'])
const title = defineModel('title', { type: String, required: true })
const query = defineModel('query', { type: String, required: true })
const content = defineModel('content', { type: String, required: true })
</script>
