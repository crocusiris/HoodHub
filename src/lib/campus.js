export const categories = [
  {
    id: 'publish', name: '发布闲置', hint: '商品信息与定价',
    questions: ['发布二手教材要填写哪些信息？', '怎么给闲置物品合理定价？', '拍商品照片时要遮挡哪些个人信息？']
  },
  {
    id: 'meet', name: '校内面交', hint: '约定地点与验货',
    questions: ['校内面交选在哪里比较安全？', '面交二手电脑时需要检查什么？', '卖家要求提前付定金，怎么办？']
  },
  {
    id: 'refund', name: '退款售后', hint: '退货退款与纠纷',
    questions: ['实物与描述不符，怎么申请退款？', '退款申请提交后多久到账？', '订单重复扣款了怎么办？']
  },
  {
    id: 'account', name: '账号问题', hint: '登录异常与安全',
    questions: ['平台登录失败，提示 401 怎么办？', '收不到登录验证码怎么办？', '怀疑账号被盗，该怎么处理？']
  }
]

const [publish, meet, refund, account] = categories.map(item => item.questions)
export const popularQuestions = [
  [publish[0], meet[0], refund[0], account[0], refund[2], meet[1]],
  [publish[1], meet[2], refund[1], account[1], publish[2], account[2]]
]

const agentNames = { general: '综合客服', technical: '技术支持', billing: '账单客服', escalation: '人工交接' }
export function agentName(id) {
  return agentNames[id] || id || '智能客服'
}

export function chatError(error) {
  if (error.name === 'TimeoutError') return '回复超时，请稍后重试。'
  if (error.status === 401 || error.status === 403) return '访问权限不足，请检查连接配置中的访问令牌。'
  if (error.status === 429) return '当前咨询较多，请稍后重试。'
  if (error.status === 422) return '问题格式有误，请修改后重新发送。'
  return '暂时无法获取回复，请检查服务连接后重试。'
}

// 仅在当前标签页保留最近的会话。访问令牌、原始响应和工具参数不写入存储。
export function historyKey(settings) {
  return JSON.stringify(['shiguang.chats', settings.backend, settings.endpoints[settings.backend], settings.userId])
}

export function rememberChat(history, id, messages) {
  if (!id) return history
  const title = messages[0].content.slice(0, 38)
  const turns = messages.filter(item => !item.error).slice(-40).map(({ id, role, content, response }) => {
    const turn = { id, role, content }
    if (response) {
      const { requestId, intent, primaryAgent, agentType, partial, supportingAgents, knowledgeUsed, escalated, routingReason, routingConfidence, latencyMs } = response
      turn.response = { requestId, intent, primaryAgent, agentType, partial, supportingAgents, knowledgeUsed, escalated, routingReason, routingConfidence, latencyMs }
    }
    return turn
  })
  return [{ id, title, messages: turns }, ...history.filter(entry => entry.id !== id)].slice(0, 15)
}

export function closeOnBackdrop(event) {
  const dialog = event.currentTarget
  if (event.target !== dialog) return
  const rect = dialog.getBoundingClientRect()
  if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close()
}

export const campusEvaluation = {
  intent_cases: [
    { message: '校园二手平台登录失败，报错 401', expected_intent: 'technical_login' },
    { message: '买二手教材时重复扣款了', expected_intent: 'payment_issue' },
    { message: '请转人工客服', expected_intent: 'human_handoff' }
  ],
  dialog_cases: []
}

const intentNames = {
  query: '信息咨询', complaint: '投诉', request: '业务办理', greeting: '问候',
  escalation: '申请升级', technical: '技术问题', billing: '账单问题', account: '账号管理',
  feedback: '使用反馈', order_status: '订单状态', logistics: '物流配送', refund: '退款申请',
  invoice: '开具发票', payment_issue: '支付异常', account_security: '账号安全',
  technical_login: '登录异常', technical_crash: '应用故障', human_handoff: '转人工', other: '其他咨询'
}
export function intentName(id) {
  return intentNames[id] || id || '未识别'
}

// 保留原始向量得分和同组排序，优先展示标题直接命中的片段。
export function prioritizeTitleMatches(results, query) {
  const term = query.trim().toLowerCase()
  return results.map(item => ({
    ...item, titleMatch: Boolean(term && item.title?.toLowerCase().includes(term))
  })).sort((a, b) => Number(b.titleMatch) - Number(a.titleMatch))
}
