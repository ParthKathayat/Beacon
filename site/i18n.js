// Hindi and English. The page is written in English. In Hindi, every piece of text is swapped as it appears, using hi.js.
// tr('text') gives the text in the language that's switched on. Anything drawn or measured by code should go through it.
const LANGKEY='beacon-lang';
let UI='en';try{UI=localStorage.getItem(LANGKEY)==='hi'?'hi':'en';}catch{}
const tidy=s=>s.replace(/&nbsp;|\u00a0/g,' ').replace(/&amp;/g,'&').replace(/\s+/g,' ').trim();
let HX,HP;const hiReady=()=>HX||(HX=new Map(),Object.entries(HI).forEach(([k,v])=>{HX.set(k,v);if(!HX.has(k.toLowerCase()))HX.set(k.toLowerCase(),v);}),HP=HI_RULES,HX);
const words=s=>s.replace(HI_WORD,m=>HI_WORDS[m]);
// a whole phrase, or null if hi.js doesn't have it
function phrase(s){hiReady();const k=tidy(s);if(!k)return null;let v=HX.get(k)??HX.get(k.toLowerCase());if(v===undefined&&k.endsWith('.')){v=HX.get(k.slice(0,-1))??HX.get(k.slice(0,-1).toLowerCase());if(v!==undefined)v+='।';}if(v!==undefined)return v;for(const[r,f]of HP){const m=k.match(r);if(m&&!(r.source.startsWith('^(.+)')&&/[.?!] [A-Z]/.test(m[1])))return typeof f==='function'?f(...m.slice(1).map(x=>x===undefined?x:inHindi(x))):f.replace(/\$(\d)/g,(_,n)=>inHindi(m[n]??''));}return null;}
// the whole phrase first, then sentence by sentence, then item by item in a list, then just the names and units
function inHindi(s){const k=tidy(s),p=phrase(k);if(p!==null)return p;for(const[r,j]of[[/(?<=[.?!”]) (?=[A-Z<“])/,' '],[/, /,', ']]){const a=k.split(r);if(a.length>1)return a.map(inHindi).join(j);}return words(k);}
const tr=s=>UI==='hi'?inHindi(s):s;

const was=new WeakMap(),ATTR=['aria-label','aria-valuetext','placeholder','alt','title'],SOFT=new Set(['B','STRONG','BR','SMALL','S']);
const skip=e=>e.closest?.('script,style,textarea,.seal,[data-lang],[lang=hi]:not(html)');
function text(n){const s=n.data;if(!/[A-Za-z]/.test(s))return;const p=inHindi(s);const v=(/^\s/.test(s)?' ':'')+p+(/\s$/.test(s)?' ':'');if(v!==s){was.set(n,[s,v]);n.data=v;}}
function attrs(e){for(const a of ATTR){const s=e.getAttribute(a);if(s&&/[A-Za-z]/.test(s)){const v=inHindi(s);if(v!==s){const o=was.get(e)||{};(o.at??={})[a]=[s,v];was.set(e,o);e.setAttribute(a,v);}}}}
function walk(n){
  if(n.nodeType===3){if(!skip(n.parentElement||n))text(n);return;}
  if(n.nodeType!==1)return;if(n.tagName==='TEXTAREA')return attrs(n);if(skip(n))return;attrs(n);
  if(n.children.length&&!n.children[8]&&[...n.children].every(c=>SOFT.has(c.tagName))){const h=n.innerHTML,v=phrase(h);if(v!==null){const o=was.get(n)||{};n.innerHTML=v;o.html=[h,n.innerHTML];was.set(n,o);return;}}
  [...n.childNodes].forEach(walk);
}
function back(n){const o=was.get(n);if(n.nodeType===3){if(o&&n.data===o[1])n.data=o[0];return;}if(n.nodeType!==1)return;if(o?.at)for(const[a,[s,v]]of Object.entries(o.at))if(n.getAttribute(a)===v)n.setAttribute(a,s);if(o?.html&&n.innerHTML===o.html[1])n.innerHTML=o.html[0];was.delete(n);[...n.childNodes].forEach(back);}
const eye=new MutationObserver(L=>{if(UI==='hi'){for(const m of L){if(m.type==='childList')m.addedNodes.forEach(n=>n.isConnected&&walk(n));else if(m.type==='attributes')attrs(m.target);else if(m.target.isConnected&&!skip(m.target.parentElement))text(m.target);}eye.takeRecords();}if(L.some(m=>m.type==='childList'))knobs();});
function knobs(){document.querySelectorAll('[data-lang]').forEach(b=>{if(!b.firstChild)b.innerHTML='<span data-s="EN">English</span><span data-s="हि">हिन्दी</span>';b.setAttribute('aria-checked',UI==='hi');b.setAttribute('aria-label',UI==='hi'?'वेबसाइट की भाषा: हिन्दी। English में बदलें':'Website language: English. Switch to Hindi');});eye.takeRecords();}
function setLang(l){
  if(UI==='hi'&&l==='en'){UI=l;back(document.body);}UI=l;document.documentElement.lang=l;
  try{localStorage.setItem(LANGKEY,l);}catch{}
  dispatchEvent(new Event('beacon:lang'));if(l==='hi')walk(document.body);knobs();
}
// the slider: tap it, drag it, or use the arrow keys
{let x0=null,moved=false;const lang=e=>e.target.closest?.('[data-lang]');
addEventListener('pointerdown',e=>{if(lang(e)){x0=e.clientX;moved=false;}});
addEventListener('pointerup',e=>{if(x0===null)return;const d=e.clientX-x0;x0=null;if(Math.abs(d)>14){moved=true;const l=d>0?'hi':'en';if(l!==UI)setLang(l);setTimeout(()=>moved=false,60);}});
addEventListener('click',e=>{if(lang(e)&&!moved)setLang(UI==='hi'?'en':'hi');});
addEventListener('keydown',e=>{if(!lang(e))return;const l={ArrowRight:'hi',ArrowLeft:'en'}[e.key];if(l&&l!==UI){e.preventDefault();setLang(l);}});}
addEventListener('DOMContentLoaded',()=>{document.documentElement.lang=UI;eye.observe(document.body,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTR});knobs();if(UI==='hi'){walk(document.body);dispatchEvent(new Event('beacon:lang'));}});
