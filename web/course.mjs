export const CHAPTERS = [
  {
    "id": 1,
    "title": "神秘的蛋",
    "subtitle": "一次小小的相遇",
    "label": "第一章"
  },
  {
    "id": 2,
    "title": "第一次相处",
    "subtitle": "让伙伴听见你的回答",
    "label": "第二章"
  },
  {
    "id": 3,
    "title": "学会照顾",
    "subtitle": "让程序根据情况做决定",
    "label": "第三章"
  },
  {
    "id": 4,
    "title": "一起生活",
    "subtitle": "让重复的事情自动发生",
    "label": "第四章"
  },
  {
    "id": 5,
    "title": "掌握技能",
    "subtitle": "把行动变成可以复用的函数",
    "label": "第五章"
  },
  {
    "id": 6,
    "title": "收拾行囊",
    "subtitle": "管理背包、商店与任务",
    "label": "第六章"
  },
  {
    "id": 7,
    "title": "留下记忆",
    "subtitle": "文件、存档与意外恢复",
    "label": "第七章"
  },
  {
    "id": 8,
    "title": "宠物世界",
    "subtitle": "模块、类与协作",
    "label": "第八章"
  },
  {
    "id": 9,
    "title": "走出游戏",
    "subtitle": "在本机建立真正的 Python 项目",
    "label": "第九章"
  },
  {
    "id": 10,
    "title": "建造小镇",
    "subtitle": "API、数据库与可交付应用",
    "label": "第十章"
  }
];

export function chapterProgress(lessons, completed, chapter) {
  const items = lessons.filter(lesson => lesson.chapter === chapter);
  return {total:items.length, done:items.filter(lesson => completed.includes(lesson.id)).length};
}

export function readAnswers(value, lessons) {
  if(value === undefined) return {};
  if(!value || typeof value !== "object" || Array.isArray(value)) throw new Error("回答存档格式不正确");
  const result = {};
  for(const [id, answers] of Object.entries(value)) {
    const lesson = lessons.find(item => item.id === id);
    if(!lesson || !Array.isArray(answers) || answers.length !== (lesson.inputs || []).length ||
      !answers.every(answer => typeof answer === "string" && Array.from(answer).length <= 200 && !/[\r\n]/.test(answer))) throw new Error("回答存档格式不正确");
    result[id] = answers;
  }
  return result;
}
