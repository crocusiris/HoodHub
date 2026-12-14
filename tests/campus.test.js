import { test } from 'node:test'
import assert from 'node:assert/strict'
import { agentName, intentName, categories, popularQuestions, chatError, rememberChat, historyKey, prioritizeTitleMatches, campusEvaluation } from '../src/lib/campus.js'

test('the two question batches cover the four services without duplicates', () => {
  const all = categories.flatMap(item => item.questions)
  assert.equal(categories.length, 4)
  assert.equal(all.length, 12)
  assert.equal(new Set(popularQuestions.flat()).size, all.length)
  assert.deepEqual(new Set(popularQuestions.flat()), new Set(all))
})

test('agent and intent labels translate supported values without hiding unknown ones', () => {
  assert.equal(agentName('billing'), '账单客服')
  assert.equal(intentName('technical_login'), '登录异常')
  assert.equal(intentName('custom'), 'custom')
  assert.equal(campusEvaluation.intent_cases.length, 3)
  assert.deepEqual(campusEvaluation.dialog_cases, [])
})

test('history is scoped by user, backend and endpoint but never by token', () => {
  const settings = { userId: 'a', backend: 'python', endpoints: { python: '/py', java: '/java' }, pythonToken: 'secret' }
  const key = historyKey(settings)
  assert.equal(key.includes('secret'), false)
  assert.notEqual(historyKey({ ...settings, userId: 'b' }), key)
  assert.notEqual(historyKey({ ...settings, backend: 'java' }), key)
  assert.notEqual(historyKey({ ...settings, endpoints: {python: '/new'} }), key)
})

test('conversation summaries omit raw API data and traces', () => {
  const turns = [
    { id: 1, role: 'user', content: '怎么发布教材？' },
    { id: 2, role: 'assistant', content: '回答', trace: 'sensitive', response: { raw: 'sensitive', intent: 'query', requestId: 'req' } }
  ]
  const saved = rememberChat([], 'one', turns)
  assert.equal(saved[0].title, turns[0].content)
  assert.equal(JSON.stringify(saved).includes('sensitive'), false)
  assert.equal(saved[0].messages[1].response.requestId, 'req')
  assert.equal(rememberChat(saved, 'one', turns).length, 1)
  assert.equal(rememberChat(saved, '', turns), saved)
})

test('history keeps at most 15 recent conversations with up to 40 turns each', () => {
  const turns = Array.from({length: 42}, (_, id) => ({id, content: '测试'}))
  let list = []
  for (let n = 1; n <= 17; n++) list = rememberChat(list, String(n), turns)
  assert.equal(list.length, 15)
  assert.equal(list[0].id, '17')
  assert.equal(list[0].messages[0].id, 2)
  assert.equal(list.at(-1).id, '3')
})

test('failed replies give actionable messages without exposing server internals', () => {
  assert.match(chatError({status: 403}), /令牌/)
  assert.match(chatError({status: 429}), /稍后/)
  assert.match(chatError({name: 'TimeoutError'}), /超时/)
  assert.doesNotMatch(chatError({status: 500, message: 'private trace'}), /private/)
})

test('title matches rise above unrelated results without changing the original scores', () => {
  const rows = [{ title: '面交', score: .72 }, { title: '退款', score: .67 }, { title: '指南｜发布教材', score: -.08 }]
  const result = prioritizeTitleMatches(rows, ' 教材 ')
  assert.deepEqual(result.map(item => item.score), [-.08, .72, .67])
  assert.equal(result[0].titleMatch, true)
  assert.equal(rows[0].title, '面交')
})
