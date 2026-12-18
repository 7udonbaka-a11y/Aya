/* 共用小工具 */
function $(id){return document.getElementById(id);}
function toast(msg){
  let t=document.querySelector('.toast');
  if(!t){t=document.createElement('div');t.className='toast';document.body.appendChild(t);}
  t.textContent=msg;t.classList.add('show');
  clearTimeout(t._h);t._h=setTimeout(()=>t.classList.remove('show'),1800);
}
function copyText(text){
  if(!text||!text.trim()){toast('目前沒有內容可以複製');return;}
  const done=()=>toast('已複製到剪貼簿 ✓');
  if(navigator.clipboard&&window.isSecureContext){
    navigator.clipboard.writeText(text).then(done).catch(()=>fallback());
  }else fallback();
  function fallback(){
    const ta=document.createElement('textarea');ta.value=text;ta.style.position='fixed';ta.style.opacity='0';
    document.body.appendChild(ta);ta.select();try{document.execCommand('copy');done();}catch(e){toast('複製失敗，請手動選取');}
    ta.remove();
  }
}
function downloadText(name,text){
  if(!text||!text.trim()){toast('目前沒有內容可以下載');return;}
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function lines(text){return (text||'').split(/\r?\n/).map(s=>s.trim()).filter(Boolean);}
function checkedValues(name){return [...document.querySelectorAll(`input[name="${name}"]:checked`)].map(i=>i.value);}
function setOut(el,text){el.textContent=text;el.classList.toggle('empty',!text);}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}

/* TBCL 臺灣華語文能力基準 等級說明（3 等 7 級） */
const TBCL_LEVELS=[
  {v:'第1級（基礎）',d:'能用最常用的詞語和短句介紹自己、表達基本需求'},
  {v:'第2級（基礎）',d:'能就熟悉的日常話題（購物、交通、飲食）進行簡單溝通'},
  {v:'第3級（基礎）',d:'能描述經驗、事件，表達簡單的理由與看法'},
  {v:'第4級（進階）',d:'能就一般社會與生活話題進行較完整的敘述與討論'},
  {v:'第5級（進階）',d:'能理解並討論抽象或專業性較高的話題'},
  {v:'第6級（精熟）',d:'能流利、精確地使用華語處理複雜的學術或工作情境'},
  {v:'第7級（精熟）',d:'接近母語者的語言使用能力'}
];
function fillLevels(sel,defaultIndex){
  TBCL_LEVELS.forEach((l,i)=>{const o=document.createElement('option');o.value=l.v;o.textContent=l.v;if(i===(defaultIndex||0))o.selected=true;sel.appendChild(o);});
}
function levelDesc(v){const l=TBCL_LEVELS.find(x=>x.v===v);return l?l.d:'';}
function outText(el){return el.classList.contains('empty')?'':el.textContent;}
