import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const script = readFileSync(new URL('../apps/references/static/references/icd10.js', import.meta.url), 'utf8');
test('ICD-10 navigation, search and codable-only clipboard controls', async () => {
  class Element {
    constructor() { this.children = []; this.value = ''; this.dataset = {}; }
    setAttribute(name,value) { this[name]=value; }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren(...nodes) { this.children = nodes; }
    get childElementCount() { return this.children.length; }
  }
  const elements = new Map(), storage = new Map(), copied = [], requests = [];
  const get = id => { if (!elements.has(id)) elements.set(id, new Element()); return elements.get(id); };
  get('icd10').dataset = {nodes: '/nodes', detail: '/detail'};
  const group = {key:'g',code:'A00-A09',title:'Group',is_leaf:false,is_codable:false};
  const leaf = {key:'l',code:'A00.0',title:'Leaf',is_leaf:true,is_codable:true};
  const location = {href:'https://test.invalid/references/icd-10/'};
  vm.runInNewContext(script, {
    URL, location, window:{addEventListener(){}},
    history:{pushState:(_state,_title,url)=>{location.href=url.href;}},
    document:{getElementById:get,createElement:()=>new Element()},
    URLSearchParams,
    localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
    navigator:{clipboard:{writeText:async t=>copied.push(t)}},
    fetch:async url=>{
      const u=new URL(url,'https://test.invalid'); requests.push(u);
      return {ok:true,json:async()=>u.pathname==='/detail'
        ? {...leaf,inclusions:[],exclusions:[],cross_references:[]}
        : {results:u.searchParams.get('parent')||u.searchParams.get('q')?[leaf]:[group],next_offset:null}};
    }
  });
  const settle=()=>new Promise(resolve=>setImmediate(resolve));
  await settle();
  const results=get('icd-results');
  assert.equal(results.children[0].children.length,2);
  assert.equal(results.children[0].children[1].textContent,'Карточка');
  results.children[0].children[0].onclick();
  await settle();
  assert.equal(requests.at(-1).searchParams.get('parent'),'g');
  await results.children[0].children[1].onclick();
  assert.deepEqual(copied,['A00.0']);
  results.children[0].children[0].onclick();
  await settle();
  assert.equal(get('icd-detail').children[0].textContent,'A00.0 — Leaf');
  assert.equal(new URL(location.href).searchParams.get('key'),'l');
  get('icd-back').onclick();
  await settle();
  assert.equal(results.children[0].children.length,2);
  assert.equal(results.children[0].children[1].textContent,'Карточка');
  get('icd-query').value=' а00 ';
  get('icd-search').onsubmit({preventDefault(){}});
  await settle();
  assert.equal(requests.at(-1).searchParams.get('q'),'а00');
  assert.equal(results.children[0].children[0].textContent,'A00.0 — Leaf');
});
