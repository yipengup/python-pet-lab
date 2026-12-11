import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const html = readFileSync(new URL('../web/advanced.html', import.meta.url), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const ids = ['time', 'shop', 'explore', 'personality', 'api', 'release'];
const key = 'python-pet-lab.advanced.v1';

function setup(saved = '[]') {
  const elements = new Map();
  const storage = new Map([[key, saved], ['python-pet-lab.save.v1', 'original-beginner-save']]);
  const sections = ['start', ...ids].map(id => ({id, hidden:false}));
  const checkboxes = ids.map(id => ({dataset:{complete:id}, checked:false, addEventListener(event, callback){this[event] = callback;}}));
  const links = ids.map(id => ({dataset:{stage:id}, setAttribute(name,value){this[name]=value;}, removeAttribute(name){delete this[name];}}));
  const selectorMap = new Map();
  for (let i=0; i<ids.length; i++) {
    selectorMap.set(`[data-complete="${ids[i]}"]`, checkboxes[i]);
    selectorMap.set(`[data-stage="${ids[i]}"] .done`, {textContent:''});
  }
  let exported;
  const sandbox = {
    console, Blob, setTimeout(callback){callback();},
    URL:{createObjectURL(blob){exported=blob;return 'blob:test';},revokeObjectURL(){}},
    location:{hash:''}, window:{addEventListener(){}},
    localStorage:{getItem:name=>storage.get(name),setItem:(name,value)=>storage.set(name,value)},
    document:{
      body:{appendChild(){}},
      getElementById(id){if(!elements.has(id))elements.set(id,{});return elements.get(id);},
      querySelector:selector=>selectorMap.get(selector),
      querySelectorAll(selector){return {'#missions > section':sections,'[data-stage]':links,'[data-complete]':checkboxes}[selector];},
      createElement(){return {click(){},remove(){}};},
    },
  };
  vm.runInNewContext(script, sandbox);
  return {elements, storage, sections, checkboxes, sandbox, exported:()=>exported};
}

test('advanced progress handles invalid saves without changing beginner progress', () => {
  const app = setup('invalid json');
  assert.equal(app.elements.get('progress').value, 0);
  app.checkboxes[0].checked = true;
  app.checkboxes[0].change();
  assert.deepEqual(JSON.parse(app.storage.get(key)), ['time']);
  assert.equal(app.storage.get('python-pet-lab.save.v1'), 'original-beginner-save');
  assert.equal(setup(app.storage.get(key)).elements.get('progress').value, 1);
  app.checkboxes[0].checked = false;
  app.checkboxes[0].change();
  assert.deepEqual(JSON.parse(app.storage.get(key)), []);
});

test('progress import merges valid records and rejects invalid records', async () => {
  const app = setup('["time"]');
  const input = app.elements.get('progress-file');
  async function upload(value) {
    const event = {target:{files:[{size:80,text:async()=>JSON.stringify(value)}],value:'chosen'}};
    await input.onchange(event);
    assert.equal(event.target.value, '');
  }
  await upload({version:1,completed:['shop','shop']});
  assert.deepEqual(JSON.parse(app.storage.get(key)), ['time','shop']);
  await upload({version:1,completed:['unknown']});
  assert.deepEqual(JSON.parse(app.storage.get(key)), ['time','shop']);
  assert.match(app.elements.get('notice').textContent, /格式不正确/);
});

test('export includes the version and completed stage ids', async () => {
  const app = setup('["time","api"]');
  app.elements.get('export').onclick();
  assert.deepEqual(JSON.parse(await app.exported().text()), {version:1,completed:['time','api']});
});

test('hash routing shows one stage and gracefully handles unknown hashes', () => {
  const app = setup();
  app.sandbox.location.hash = '#shop';
  vm.runInNewContext('select()', app.sandbox);
  assert.deepEqual(app.sections.filter(section=>!section.hidden).map(section=>section.id), ['shop']);
  app.sandbox.location.hash = '#missing';
  vm.runInNewContext('select()', app.sandbox);
  assert.deepEqual(app.sections.filter(section=>!section.hidden).map(section=>section.id), ['start']);
});
