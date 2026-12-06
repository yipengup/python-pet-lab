// Original code-native artwork. Learner-controlled text never becomes HTML.
const ART = `
  <div class="scene-top"><span class="location">✦ 萌芽森林 · 初生之地</span><span id="scene-weather">晨光微暖</span></div>
  <div class="cloud cloud-one" aria-hidden="true"></div><div class="cloud cloud-two" aria-hidden="true"></div>
  <div class="sunbeam" aria-hidden="true"></div>
  <div class="motes" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></div>
  <div id="scene-bubble" class="scene-bubble" aria-hidden="true">里面好像有什么在动……</div>
  <div class="actor-shadow" aria-hidden="true"></div>
  <button id="pet" class="pet-actor" aria-label="轻轻摸摸宠物蛋" title="轻轻摸摸它">
    <svg viewBox="0 0 200 220" aria-hidden="true">
      <defs><linearGradient id="fur" x1="0" y1="0" x2="0.7" y2="1"><stop stop-color="#fffae5"/><stop offset="1" stop-color="#dce5bd"/></linearGradient><linearGradient id="shell-fill" x2="1" y2="1"><stop stop-color="#fff6d6"/><stop offset="1" stop-color="#d8cda1"/></linearGradient></defs>
      <g class="creature">
        <g class="body-breath">
          <path class="ear ear-left" d="M66 102C30 88 29 28 48 20c19-6 31 56 31 77" fill="url(#fur)" stroke="#96a583" stroke-width="2"/><path class="ear ear-right" d="M123 94c-5-24 8-75 25-73 22 3 19 69-10 86" fill="url(#fur)" stroke="#96a583" stroke-width="2"/>
          <path d="M53 38q-3 31 17 51M145 39q7 28-11 51" stroke="#dfbfa5" stroke-width="10" stroke-linecap="round" opacity=".6"/>
          <path d="M99 85q-25-28-1-41 18 15 1 41" fill="#729776"/><path d="M98 81q-1-26 26-26-1 24-26 26" fill="#97b385"/>
          <path d="M41 154c-14-62 16-79 59-79 49 0 70 33 59 80-5 25-23 42-59 42-33 0-53-15-59-43" fill="url(#fur)" stroke="#96a583" stroke-width="2"/>
          <ellipse cx="99" cy="165" rx="36" ry="24" fill="#fff9df" opacity=".7"/>
          <g class="paw paw-left"><ellipse cx="44" cy="154" rx="13" ry="20" fill="#e5eac9" stroke="#96a583" stroke-width="2"/></g>
          <g class="paw paw-right"><ellipse cx="155" cy="154" rx="13" ry="20" fill="#e5eac9" stroke="#96a583" stroke-width="2"/></g>
          <ellipse cx="68" cy="192" rx="19" ry="9" fill="#d7deba" stroke="#96a583" stroke-width="2"/><ellipse cx="132" cy="192" rx="19" ry="9" fill="#d7deba" stroke="#96a583" stroke-width="2"/>
          <g class="face"><g class="eyes"><ellipse cx="76" cy="125" rx="4.5" ry="7" fill="#405548"/><ellipse cx="124" cy="125" rx="4.5" ry="7" fill="#405548"/><circle cx="77" cy="123" r="1.5" fill="white"/><circle cx="125" cy="123" r="1.5" fill="white"/></g>
          <ellipse cx="59" cy="140" rx="12" ry="6" fill="#e9b5a2" opacity=".6"/><ellipse cx="141" cy="140" rx="12" ry="6" fill="#e9b5a2" opacity=".6"/>
          <path class="mouth" d="M92 142q8 9 16 0" stroke="#65725a" stroke-width="2.5" stroke-linecap="round" fill="none"/>
          </g>
          <g class="scarf"><path d="M56 159q43 15 88-1l-4 12q-40 14-82 0z" fill="#d98d60"/><path d="m128 164 15 31-18-4-10-25" fill="#c97952"/></g>
        </g>
      </g>
      <g class="egg">
        <g class="shell-left"><path d="M100 60c-32 0-60 54-60 91 0 33 26 49 60 49l-9-38 17-20-15-24 13-22z" fill="url(#shell-fill)" stroke="#b8b18c" stroke-width="2"/><ellipse cx="65" cy="133" rx="10" ry="14" fill="#a8b58c" opacity=".6"/><ellipse cx="78" cy="177" rx="9" ry="6" fill="#c6b58e"/></g>
        <g class="shell-right"><path d="m100 60 6 36-13 22 15 24-17 20 9 38c34 0 60-16 60-49 0-37-28-91-60-91" fill="url(#shell-fill)" stroke="#b8b18c" stroke-width="2"/><ellipse cx="126" cy="111" rx="10" ry="15" fill="#a8b58c" opacity=".5"/><ellipse cx="138" cy="163" rx="7" ry="10" fill="#c6b58e"/></g>
      </g>
    </svg>
  </button>
  <div id="scene-effects" aria-hidden="true"></div>
  <div id="berry-basket" class="berry-basket" hidden><div id="berries-art" class="berries-art" aria-hidden="true"></div><span id="berries-count"></span></div>
  <div id="juice-cup" class="juice-cup" hidden><div class="glass" aria-hidden="true"><div class="juice-liquid"></div></div><span id="juice-amount"></span></div>
  <div class="scene-sign" id="scene-sign">一颗等待问候的蛋</div>
  <div class="scene-controls"><button id="motion" aria-pressed="false">减少动态</button><button id="replay">重看孵化</button><button id="skip" hidden>跳过演出</button></div>`;

export function visualState(completed, pet = {}) {
  const berries = Number.isSafeInteger(pet.berries) && pet.berries >= 0 ? pet.berries : null;
  return {juice: typeof pet.juice === "number" && Number.isFinite(pet.juice) && pet.juice >= 0 && pet.juice <= 1000 ? pet.juice : null, hatched: completed.length > 0, scarf: completed.includes("graduate"), berries,
    mood: typeof pet.mood === "string" ? Array.from(pet.mood).slice(0, 60).join("") : "",
    name: typeof pet.name === "string" ? Array.from(pet.name).slice(0, 40).join("") : ""};
}

export function readCompanion(value) {
  if(value === undefined) return {};
  if(!value || typeof value !== "object" || Array.isArray(value)) throw new Error("宠物状态格式不正确");
  const result = {};
  for(const [key, limit] of [["name",40],["mood",60]]) {
    if(value[key] !== undefined) {
      if(typeof value[key] !== "string" || Array.from(value[key]).length > limit) throw new Error("宠物文字状态格式不正确");
      result[key] = value[key];
    }
  }
  if(value.berries !== undefined) {
    if(!Number.isInteger(value.berries) || value.berries < 0 || value.berries > 999999) throw new Error("莓果数量格式不正确");
    result.berries = value.berries;
  }
  for(const key of ["energy","hunger"]) {
    if(value[key] !== undefined) {
      if(!Number.isInteger(value[key]) || value[key] < 0 || value[key] > 100) throw new Error("体力或饥饿值格式不正确");
      result[key] = value[key];
    }
  }
  if(value.juice !== undefined) {
    if(typeof value.juice !== "number" || !Number.isFinite(value.juice) || value.juice < 0 || value.juice > 1000) throw new Error("果汁数量格式不正确");
    result.juice = value.juice;
  }
  return result;
}

export class PetStage {
  constructor(host) {
    this.host = host; this.timer = null; this.visual = visualState([]); this.busy = false;
    host.innerHTML = ART;
    this.systemMotion = matchMedia("(prefers-reduced-motion: reduce)");
    try {const stored = localStorage.getItem("python-pet-lab.motion"); this.reduced = stored === null ? this.systemMotion.matches : stored === "reduced";} catch {this.reduced = this.systemMotion.matches;}
    this.el("motion").onclick = () => {this.reduced = !this.reduced; try {localStorage.setItem("python-pet-lab.motion", this.reduced ? "reduced" : "full");} catch {} this.applyMotion(); this.finish();};
    this.systemMotion.addEventListener("change", event => {this.reduced = event.matches; this.applyMotion(); this.finish();});
    this.el("skip").onclick = () => this.finish();
    this.el("replay").onclick = () => {if(this.busy) return; this.effect("hatch", "咔嚓！原来，第一声问候真的能唤醒生命。", 2800);};
    this.el("pet").onclick = () => {if(this.busy) return; this.effect(this.visual.hatched ? "happy" : "wiggle", this.visual.hatched ? "嘿嘿，再摸摸我的耳朵！" : "咚咚……它好像听见你了。", 1400);};
    this.applyMotion();
    this.panel = document.getElementById("scene-panel");
    this.toggle = document.getElementById("scene-toggle");
    try {this.collapsed = localStorage.getItem("python-pet-lab.scene.collapsed") === "true";} catch {this.collapsed = false;}
    this.toggle.onclick = () => {
      this.collapsed = !this.collapsed;
      try {localStorage.setItem("python-pet-lab.scene.collapsed", String(this.collapsed));} catch {}
      this.finish(); this.applyCollapse();
    };
    this.applyCollapse();
  }
  applyCollapse() {
    this.host.hidden = this.collapsed;
    this.panel.classList.toggle("is-collapsed", this.collapsed);
    this.toggle.setAttribute("aria-expanded", String(!this.collapsed));
    this.toggle.textContent = this.collapsed ? "展开场景 ↓" : "收起场景 ↑";
    if(!this.collapsed && this.busy) this.host.dataset.action = "thinking";
  }
  el(id) {return this.host.querySelector(`#${id}`);}
  applyMotion() {this.host.classList.toggle("reduced-motion", this.reduced); this.el("motion").setAttribute("aria-pressed", String(this.reduced || this.systemMotion.matches)); this.el("motion").textContent = this.reduced || this.systemMotion.matches ? "动态已减少" : "减少动态";}
  sync(completed, pet) {
    this.visual = visualState(completed, pet);
    this.host.dataset.hatched = String(this.visual.hatched);
    this.host.dataset.scarf = String(this.visual.scarf);
    this.host.dataset.picnic = String(completed.includes("picnic"));
    this.el("pet").setAttribute("aria-label", this.visual.hatched ? "轻轻摸摸宠物" : "轻轻摸摸宠物蛋");
    this.el("replay").disabled = !this.visual.hatched || this.busy;
    this.el("scene-sign").textContent = this.visual.name || (this.visual.hatched ? "你的森林小伙伴" : "一颗等待问候的蛋");
    this.el("berry-basket").hidden = this.visual.berries === null;
    this.el("berries-art").replaceChildren(...Array.from({length: Math.min(this.visual.berries ?? 0, 12)}, (_, index) => {
      const berry = document.createElement("i"); berry.className = "berry"; berry.style.setProperty("--i",index); return berry;
    }));
    this.el("berries-count").textContent = this.visual.berries === null ? "" : `${this.visual.berries} 颗莓果${this.visual.berries > 12 ? " · 画面展示前 12 颗" : ""}`;
    this.el("juice-cup").hidden = this.visual.juice === null;
    this.el("juice-amount").textContent = this.visual.juice === null ? "" : `${Number(this.visual.juice.toFixed(3))} 升果汁`;
    this.el("juice-cup").style.setProperty("--fill", `${Math.min((this.visual.juice || 0) / 3, 1) * 100}%`);
    const vitals = document.getElementById("pet-vitals");
    if(vitals) vitals.textContent = [Number.isInteger(pet.energy) ? `体力 ${pet.energy}` : "",Number.isInteger(pet.hunger) ? `饥饿 ${pet.hunger}` : ""].filter(Boolean).join(" · ");
    const mood = document.getElementById("pet-mood"); if(mood) mood.textContent = this.visual.mood || (this.visual.hatched ? "对世界充满好奇" : "等待相遇");
    const memories = document.getElementById("memories");
    if(memories) {for(const item of memories.querySelectorAll("[data-memory]")) {const unlocked = completed.includes(item.dataset.memory); item.classList.toggle("unlocked", unlocked); item.setAttribute("aria-label", `${item.dataset.label}${unlocked ? "，已获得" : "，尚未获得"}`);}}
  }
  finish() {
    clearTimeout(this.timer); this.host.dataset.action = "idle";
    this.el("skip").hidden = true; this.el("scene-effects").replaceChildren();
  }
  idle(text) {this.busy = false; this.el("pet").disabled = false; this.el("replay").disabled = !this.visual.hatched; this.finish(); if(text) this.el("scene-bubble").textContent = text;}
  thinking() {this.finish(); this.busy = true; this.el("pet").disabled = true; this.el("replay").disabled = true; this.host.dataset.action = "thinking"; this.el("scene-bubble").textContent = "让我看看……你的魔法正在发生。";}
  effect(action, text, duration = 1600) {
    this.busy = false; this.finish(); this.el("scene-bubble").textContent = text;
    if(this.collapsed || this.reduced || this.systemMotion.matches) return;
    // Force a fresh animation when the same action is triggered repeatedly.
    void this.host.offsetWidth;
    this.host.dataset.action = action;
    this.el("skip").hidden = false;
    if(["happy","hatch","graduate","name"].includes(action)) {
      this.el("scene-effects").replaceChildren(...Array.from({length: action === "graduate" ? 16 : 7}, (_, index) => {const star = document.createElement("span"); star.className = "celebration-leaf"; star.textContent = index % 3 ? "✦" : "·"; star.style.setProperty("--i", index); return star;}));
    }
    this.timer = setTimeout(() => this.finish(),duration);
  }
  result(lesson, first, passed, celebration) {
    if(!passed) {this.effect("think", "嗯……程序跑起来了！再对照任务看看，我们一起找线索。"); return;}
    const actions = {hello: first ? "hatch" : "happy", name:"name", food:"eat", mood:"happy", graduate:"graduate", owner:"name", greeting:"happy", count:"eat", juice:"happy", picnic:"graduate"};
    this.effect(actions[lesson] || (["care_plan","safe_steps","care_skill","shop_data","trail_stream","typed_pet","release_plan","graduation"].includes(lesson) ? "graduate" : "happy"), celebration, lesson === "hello" && first ? 2800 : lesson === "graduate" && first ? 2600 : 1600);
  }
}
