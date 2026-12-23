// 询问 AI page (views/Ask.vue): what AskAiCard says there instead of offerDetail.ask's company-specific lines.
export default {
  zh: {
    welcome: '关于整个求职过程，想问什么都可以：这周要做什么、先处理哪家、几家公司怎么比较……AI 会看到所有公司的状态、待办和日程；问题里写出公司名，还会带上那家公司的详细资料。',
    suggest: {
      week: '这周我要做哪些事？按时间排好。',
      deadlines: '有哪些快到期或已经过期的待办和日程？',
      priority: '现在应该优先推进哪几家公司？为什么？',
      compare: '把选考中的公司按待遇、背调评分和进度比较一下。',
    },
  },
  en: {
    welcome: 'Ask anything about your whole job hunt: what to do this week, which company comes first, how the companies compare, ... The AI sees the status, to-dos and schedule of every company; name a company in your question and it also gets everything about that company.',
    suggest: {
      week: 'What do I have to do this week? Put it in order.',
      deadlines: 'Which to-dos and schedule items are due soon or already overdue?',
      priority: 'Which companies should I focus on now, and why?',
      compare: 'Compare the companies I am interviewing with by pay, research score and progress.',
    },
  },
  ja: {
    welcome: '就職活動全体について何でも聞けます：今週やること、どの企業を優先するか、企業の比較など。AI はすべての企業の状況・ToDo・日程を見て答えます。質問に企業名を書くと、その企業の詳しい資料も渡します。',
    suggest: {
      week: '今週やることを時間順にまとめて',
      deadlines: '締切が近い、または過ぎている ToDo や日程は？',
      priority: '今どの企業を優先して進めるべき？理由も教えて',
      compare: '選考中の企業を待遇・企業調査スコア・進み具合で比較して',
    },
  },
}
