<template>
  <section class="work-page">
    <div class="row-heading page-heading">
      <div><h1>评测中心</h1><p>检查问题分流、回复质量和历史回归情况。</p></div>
      <div class="actions">
        <button v-if="backend === 'python'" class="secondary" :disabled="busy" @click="$emit('run', campusEvaluation)">校园快测</button>
        <button class="primary" :disabled="busy" @click="$emit('run', null)"><AppIcon name="play"/>完整评测</button>
      </div>
    </div>
    <div v-if="running" class="panel empty-state" role="status">
      <AppIcon name="refresh" class="spinning"/>
      <h2>正在评测</h2><p>{{ progress || '正在提交任务…' }}</p>
    </div>
    <template v-else-if="report">
      <div class="panel metrics">
        <div><span>通过率</span><strong>{{ report.valid_total === 0 ? '无有效评分' : formatPercent(report.pass_rate) }}</strong></div>
        <div><span>通过 / 有效用例</span><strong>{{ report.passed }} / {{ report.valid_total ?? report.total }}</strong></div>
        <div><span>评分失败 / 总数</span><strong>{{ report.evaluation_errors ?? 0 }} / {{ report.total }}</strong></div>
        <div><span>回归问题</span><strong>{{ report.regressions?.length || 0 }}</strong></div>
      </div>
      <section class="panel">
        <h2>平均评分</h2>
        <p v-if="!Object.keys(report.avg_scores || {}).length" class="muted">没有有效评分，请查看失败原因。</p>
        <div v-for="(value, key) in report.avg_scores" :key="key" class="score-row">
          <span>{{ scoreNames[key] || key }}</span>
          <progress :value="Number(value)" max="1"></progress>
          <strong>{{ Number(value).toFixed(2) }}</strong>
        </div>
        <details v-for="result in report.results" :key="result.test_id">
          <summary>{{ result.test_id === 'intent_recognition' ? '意图识别' : result.metadata?.question || result.test_id }} · {{ result.passed ? '通过' : '未通过' }}</summary>
          <p v-if="result.metadata?.response">{{ result.metadata.response }}</p>
          <p v-if="result.scores?.overall != null">综合评分 {{ Number(result.scores.overall).toFixed(3) }}</p>
          <p v-else>{{ result.detail }}</p>
          <p v-if="result.metadata?.deterministic_checks?.agent === false" class="danger">负责的客服与预期不符</p>
          <p v-if="result.metadata?.judge_failed" class="danger">评分失败，已尝试 {{ result.metadata.judge_attempts ?? '—' }} 次。{{ result.metadata.judge_error || '模型未返回有效评分' }}</p>
          <div v-for="item in result.metadata?.cases" :key="item.message" class="skill-item">
            <strong>{{ item.message }}</strong><span>预期 {{ intentName(item.expected) }}</span><span>实际 {{ intentName(item.predicted) }}</span>
          </div>
        </details>
      </section>
      <section class="panel">
        <h2>优化建议</h2>
        <p v-if="report.regression_note" class="muted">{{ report.regression_note }}</p>
        <p v-for="(item, index) in report.recommendations" :key="index">{{ item }}</p>
        <p v-if="!report.recommendations?.length" class="muted">本次评测没有返回额外建议。</p>
        <p v-for="(item, index) in report.regressions" :key="index" class="danger">回归问题 · {{ typeof item === 'string' ? item : JSON.stringify(item) }}</p>
      </section>
    </template>
    <div v-else class="panel empty-state">
      <AppIcon name="chart"/>
      <h2>选择评测范围</h2>
      <p v-if="backend === 'python'">校园快测会用登录异常、重复扣款和转人工三个问题检查意图识别。</p>
      <p>完整评测还会生成对话并评分，在本地运行可能需要几分钟。</p>
    </div>
  </section>
</template>

<script setup>
import AppIcon from './AppIcon.vue'
import { campusEvaluation, intentName } from '../lib/campus.js'
defineProps(['backend', 'busy', 'running', 'progress', 'report'])
defineEmits(['run'])
const scoreNames = { intent_accuracy: '意图准确率', accuracy: '准确性', relevance: '相关性', completeness: '完整性', helpfulness: '帮助程度' }
function formatPercent(value) {
  const n = Number(value || 0)
  return (n <= 1 ? n * 100 : n).toFixed(1) + '%'
}
</script>
