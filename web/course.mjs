export const CHAPTERS = [
  {id:1, title:"神秘的蛋", subtitle:"一次小小的相遇"},
  {id:2, title:"第一次相处", subtitle:"让伙伴听见你的回答"}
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
