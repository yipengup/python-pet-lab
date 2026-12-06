import {CHAPTERS, chapterProgress, readAnswers} from "./course.mjs";
import {PetStage, readCompanion} from "./stage.mjs";
const $ = id => document.getElementById(id);
const KEY = "python-pet-lab.save.v1";
let lessons, save = {version:1, current:0, completed:[], drafts:{}, name:""};
let worker = null, timer, hintIndex = 0;
const stage = new PetStage($("scene-host"));
let scenePet = {};
function validate(value) {
  if (!value || value.version !== 1 || !Number.isInteger(value.current) || value.current < 0 || value.current >= lessons.length ||
      !Array.isArray(value.completed) || !value.completed.every(id => lessons.some(l => l.id === id)) ||
      !value.drafts || typeof value.drafts !== "object" || Array.isArray(value.drafts) ||
      !Object.entries(value.drafts).every(([id,code]) => lessons.some(l => l.id === id) && typeof code === "string" && code.length <= 50000) ||
      typeof value.name !== "string" || Array.from(value.name).length > 40) throw new Error("存档格式不正确或版本不兼容");
  value.answers = readAnswers(value.answers, lessons);
  value.companion = readCompanion(value.companion);
  value.completed = [...new Set(value.completed)];
  return value;
}
function persist() {
  try { localStorage.setItem(KEY, JSON.stringify(save)); }
  catch { $("runtime").textContent = "浏览器无法保存进度，请使用导出存档。"; }
}
function refresh() {
  const active = lessons[save.current];
  const chapter = CHAPTERS.find(item => item.id === active.chapter);
  const label = chapter.label;
  const progress = chapterProgress(lessons, save.completed, chapter.id);
  $("progress").textContent = `${progress.done} / ${progress.total}`;
  $("bar").max = progress.total; $("bar").value = progress.done;
  $("progress-caption").textContent = `当前章节 · 全部旅程已完成 ${save.completed.length} / ${lessons.length} 关`;
  $("chapter-label").textContent = `${label} / ${chapter.title}`;
  $("scene-chapter").textContent = `${label} · ${chapter.subtitle}`;
  $("map-chapter").textContent = `CHAPTER ${String(chapter.id).padStart(2,"0")}`;
  $("map-heading").textContent = `${label} · ${chapter.title}`;
  $("chapter-select").value = String(chapter.id);
  $("next").hidden = !save.completed.includes(active.id) || save.current >= lessons.length - 1;
  $("next").textContent = lessons[save.current + 1]?.chapter !== active.chapter ? `开启${CHAPTERS.find(item => item.id === lessons[save.current + 1]?.chapter)?.label || "新章节"}` : "前往下一关";
  stage.sync(save.completed, {name:save.name, ...scenePet});
  $("pet-name").textContent = scenePet.name || save.name || (save.completed.length ? "刚认识的小伙伴" : "尚未孵化的伙伴");
  $("lessons").replaceChildren(...lessons.map((lesson,index) => ({lesson,index})).filter(item => item.lesson.chapter === active.chapter).map(({lesson,index}, position) => {
    const button = document.createElement("button");
    const number = document.createElement("span"); number.className = "step-number";
    number.textContent = save.completed.includes(lesson.id) ? "✓" : String(position + 1).padStart(2,"0");
    const title = document.createElement("span"); title.textContent = lesson.title.replace(/^\d+ · /, "");
    button.append(number, title);
    button.className = `${index === save.current ? "active" : ""} ${save.completed.includes(lesson.id) ? "done" : ""}`;
    if(index === save.current) button.setAttribute("aria-current", "step");
    button.onclick = () => select(index);
    return button;
  }));
}
function select(index) {
  stop(false); save.current = index; hintIndex = 0;
  const lesson = lessons[index];
  for (const field of ["title","concept","story","goal","knowledge","challenge","solution"]) $(field).textContent = lesson[field];
  $("code").value = save.drafts[lesson.id] ?? lesson.starter;
  $("fixture-panel").hidden = !Object.keys(lesson.files || {}).length;
  $("fixture-files").replaceChildren(...Object.entries(lesson.files || {}).map(([filename, content]) => {
    const details = document.createElement("details"); const title = document.createElement("summary");
    title.textContent = filename; const code = document.createElement("pre"); code.textContent = content;
    details.append(title, code); return details;
  }));
  $("lab-panel").hidden = !lesson.lab;
  $("lab-link").href = `practice-guide.html#${lesson.lab || "environment"}`;
  $("input-panel").hidden = !lesson.inputs?.length;
  $("input-fields").replaceChildren(...(lesson.inputs || []).map((spec, position) => {
    const label = document.createElement("label"); label.textContent = `${position + 1}. ${spec.label}`;
    const input = document.createElement("input"); input.type = "text"; input.maxLength = 200;
    input.value = save.answers?.[lesson.id]?.[position] ?? spec.value;
    input.oninput = () => {
      save.answers ??= {};
      save.answers[lesson.id] = [...$("input-fields").querySelectorAll("input")].map(field => field.value);
      persist();
    };
    label.append(input); return label;
  }));
  $("hint-text").hidden = true; $("hint").textContent = "给我一点提示";
  document.querySelector("details").open = false;
  $("output").textContent = "点击运行，看看你的代码会发生什么。";
  $("feedback").textContent = ""; $("feedback").className = ""; $("next").hidden = true;
  $("pet-speech").textContent = save.completed.length ? "欢迎回来！我们继续今天的冒险吧。" : "它在等你的第一声问候。";
  stage.idle(save.completed.length ? "你回来啦！今天会有什么新发现？" : "里面好像有什么在动……");
  refresh(); persist();
}
function stop(message = true) {
  clearTimeout(timer);
  stage.idle();
  if (worker) {worker.terminate(); worker = null; if(message) {$("feedback").textContent = "已停止。检查循环或减少任务量后，可以重新运行。"; $("output").textContent = "（运行已停止）"; stage.idle("先歇一下，准备好后我们再试一次。 ");}}
  $("run").disabled = false; $("stop").disabled = true;
  for(const field of $("input-fields").querySelectorAll("input")) field.disabled = false;
  $("runtime").textContent = "Python 在浏览器运行，你可以随时停止。";
}
function timeout(ms, text) { clearTimeout(timer); timer = setTimeout(() => {stop(false); $("feedback").textContent = text;}, ms); }
$("run").onclick = () => {
  stop(false);
  const lesson = lessons[save.current];
  save.drafts[lesson.id] = $("code").value; persist();
  $("run").disabled = true; $("stop").disabled = false; $("next").hidden = true;
  $("feedback").textContent = ""; $("feedback").className = "";
  $("output").textContent = "正在准备 Python…首次需要下载运行时，请保持联网。";
  $("runtime").textContent = "加载运行时中，可点击停止取消。";
  for(const field of $("input-fields").querySelectorAll("input")) field.disabled = true;
  stage.thinking();
  worker = new Worker("worker.js");
  timeout(120000,"运行时加载超时，请检查网络能否访问 cdn.jsdelivr.net，然后重试。");
  worker.onerror = () => {stop(false); $("output").textContent = "无法加载 Python。请检查网络是否能访问 cdn.jsdelivr.net，稍后重新运行。";};
  worker.onmessage = ({data}) => {
    if (data.type === "ready") {$("output").textContent = "正在执行你的代码…"; $("runtime").textContent = "正在执行…"; timeout(10000,"执行超过 10 秒，已停止。检查是否存在无限循环。"); return;}
    stop(false);
    if(data.type === "failure") {$("output").textContent = data.error; $("feedback").textContent = "运行环境加载失败，请检查网络后重试。"; return;}
    $("output").textContent = data.output || "（程序没有输出）";
    if(!data.error) {scenePet = {...scenePet, ...readCompanion(data.pet || {})}; save.companion = scenePet; persist(); refresh();}
    if(data.error) {
      stage.effect("think", "没关系，我们一起看看哪里需要调整。", 1800);
      $("output").textContent += "\n" + data.error;
      $("feedback").textContent = /SyntaxError/.test(data.error) ? "语法提示：检查英文引号、括号是否配对，以及冒号和缩进。" : /NameError/.test(data.error) ? "变量提示：先给变量赋值，再使用它，并检查名字是否拼写一致。" : /EOFError/.test(data.error) ? "输入提示：回答已经读完。检查 input() 次数是否与下方准备的回答数量一致。" : /ValueError/.test(data.error) ? "转换提示：int() 需要整数文字，float() 可以读取小数。检查准备的回答里是否有不能转换的内容。" : /TypeError/.test(data.error) ? "类型提示：input() 读到的是文字。计算前试着用 int() 或 float() 转换。" : /IndentationError/.test(data.error) ? "缩进提示：同一个代码块使用相同缩进，建议每层四个空格。" : /FileNotFoundError/.test(data.error) ? "文件提示：每次网页运行都有新目录。检查配套文件名称，或先用代码创建文件；本地实验可以持久保存。" : /KeyError/.test(data.error) ? "字典提示：检查键的拼写，读取可选字段可尝试 get()。" : /IndexError/.test(data.error) ? "索引提示：列表从 0 开始编号，检查索引是否超出范围。" : "看报错末尾和 adventure.py 的行号，修改后再试。出错也是探索的一部分。";
    } else if(data.passed) {
      const first = !save.completed.includes(lesson.id);
      if(first) save.completed.push(lesson.id);
      if(data.name) save.name = data.name;
      persist(); refresh();
      $("pet-speech").textContent = lesson.celebration;
      stage.result(lesson.id, first, true, lesson.celebration);
      $("feedback").className = "success";
      $("feedback").textContent = lesson.celebration + " 现在试试右侧的自由实验吧。";
      $("next").hidden = save.current === lessons.length - 1;
    } else {stage.result(lesson.id, false, false, ""); $("feedback").textContent = "代码运行成功！还差一点：" + lesson.goal;}
  };
  worker.postMessage({code:$("code").value,id:lesson.id,answers:[...$("input-fields").querySelectorAll("input")].map(field => field.value),files:lesson.files || {},assessment:lesson.assessment ? {...lesson.assessment,solution:lesson.solution,files:lesson.files || {}} : null});
};
$("stop").onclick = () => stop();
$("next").onclick = () => select(save.current + 1);
$("chapter-select").onchange = event => {
  const chapter = Number(event.target.value);
  const first = lessons.findIndex(lesson => lesson.chapter === chapter && !save.completed.includes(lesson.id));
  select(first >= 0 ? first : lessons.findIndex(lesson => lesson.chapter === chapter));
};
$("reset").onclick = () => {if(confirm("恢复本关的初始代码？你在本关写的代码会被替换。")) {stop(false); delete save.drafts[lessons[save.current].id]; select(save.current);}};
$("hint").onclick = () => {const hints = lessons[save.current].hints; $("hint-text").hidden = false; $("hint-text").textContent = hints[Math.min(hintIndex++,hints.length-1)]; $("hint").textContent = hintIndex >= hints.length ? "再次查看提示" : "再给一点提示";};
$("code").addEventListener("input", () => {save.drafts[lessons[save.current].id] = $("code").value; persist();});
$("code").addEventListener("keydown", event => {if(event.key === "Tab") {event.preventDefault(); const el = event.target; el.setRangeText("    ",el.selectionStart,el.selectionEnd,"end"); el.dispatchEvent(new Event("input"));} if((event.ctrlKey || event.metaKey) && event.key === "Enter") {event.preventDefault(); if(!$("run").disabled) $("run").click();}});
$("export").onclick = () => {const url = URL.createObjectURL(new Blob([JSON.stringify(save,null,2)],{type:"application/json"})); const a = document.createElement("a"); a.href = url; a.download = "pet-lab-save.json"; a.click(); setTimeout(() => URL.revokeObjectURL(url),1000);};
$("import").onclick = () => $("savefile").click();
$("savefile").onchange = async event => {
  const file = event.target.files[0]; if(!file) return;
  try {if(file.size > 400000) throw new Error("存档文件太大"); const incoming = validate(JSON.parse(await file.text())); if(confirm("导入将替换当前进度和代码，是否继续？")) {save = incoming; scenePet = save.companion || {}; select(save.current);}}
  catch(error) {alert("导入失败：" + error.message);} finally {event.target.value = "";}
};
try {
  const response = await fetch("lessons.json"); if(!response.ok) throw new Error("关卡加载失败"); lessons = await response.json();
  try {const saved = localStorage.getItem(KEY); if(saved) save = validate(JSON.parse(saved));} catch {$("pet-speech").textContent = "旧存档无法读取，已开始新旅程。";}
  $("chapter-select").replaceChildren(...CHAPTERS.map(chapter => {
    const option = document.createElement("option"); option.value = chapter.id; option.textContent = `${chapter.label} · ${chapter.title}`; return option;
  }));
  scenePet = save.companion || {};
  select(save.current);
} catch(error) {$("output").textContent = "启动失败：" + error.message + "。请通过 python app.py 启动，不要直接打开 HTML 文件。"; $("run").disabled = true;}
