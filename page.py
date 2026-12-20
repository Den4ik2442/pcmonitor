"""Страница панели (HTML, CSS и JS одной строкой). Токен подставляется при отдаче."""
PAGE = r"""<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>PC Monitor</title>
<style>
:root{color-scheme:dark;--bg:#0a0d14;--panel:#141a26;--panel2:#1a2232;--line:#243047;--text:#e9edf5;--mute:#8b96ab;--blue:#5b8cff;--violet:#9b7bff;--green:#34d399;--amber:#fbbf4c;--red:#ff6b78;--shadow:0 1px 0 rgba(255,255,255,.03) inset,0 8px 24px rgba(0,0,0,.28);--glow:#1b2748}
:root[data-theme=light]{color-scheme:light;--bg:#eef1f7;--panel:#fff;--panel2:#f3f5fa;--line:#dde3ee;--text:#18202f;--mute:#667085;--shadow:0 1px 2px rgba(16,24,40,.06),0 6px 18px rgba(16,24,40,.06);--glow:#dfe8ff;--green:#0f9f6e;--amber:#c97800;--red:#e0434b;--blue:#3e6df0;--violet:#7c5ce6}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;background:radial-gradient(900px 480px at 85% -8%,var(--glow),transparent),var(--bg);color:var(--text);font:14px/1.45 "Segoe UI Variable","Segoe UI",system-ui,sans-serif}
.muted{color:var(--mute)}b{font-weight:600}
aside{width:232px;flex:none;padding:22px 14px;position:sticky;top:0;height:100vh;border-right:1px solid var(--line);display:flex;flex-direction:column}
.brand{display:flex;align-items:center;gap:11px;padding:0 10px 22px}
.logo{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,#3b6cf0,#8a5cf0);display:grid;place-items:center;box-shadow:0 6px 16px rgba(80,100,240,.4)}
.logo svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.brand b{display:block;font-size:16px}.brand span{font-size:12px;color:var(--mute)}
nav button{display:flex;align-items:center;gap:11px;width:100%;text-align:left;background:none;border:0;color:var(--mute);font:inherit;padding:10px 12px;border-radius:10px;cursor:pointer;margin-bottom:2px;transition:.15s}
nav button svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex:none}
nav button:hover{color:var(--text);background:var(--panel)}
nav button.on{color:#fff;background:linear-gradient(90deg,#3566e0,#7857e0);box-shadow:0 6px 16px rgba(80,90,230,.3)}
.ver{margin-top:auto;padding:10px 12px;font-size:12px;color:var(--mute)}
main{flex:1;min-width:0;padding:24px 28px 40px;max-width:1560px}
.top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:18px;flex-wrap:wrap}
h2{margin:0;font-size:22px;font-weight:650}
.pills{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.pill{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border-radius:20px;background:var(--panel);border:1px solid var(--line);font-size:12.5px;color:var(--mute)}
.pill i{width:8px;height:8px;border-radius:50%;background:var(--c,var(--green));box-shadow:0 0 8px var(--c,var(--green))}
.icon{width:34px;height:34px;border-radius:50%;border:1px solid var(--line);background:var(--panel);color:var(--text);cursor:pointer;font-size:15px}
.icon:hover{background:var(--panel2)}
#alert{display:none;background:rgba(255,107,120,.12);border:1px solid var(--red);color:var(--red);border-radius:14px;padding:13px 16px;margin-bottom:16px;font-weight:600}
#alert.warn{background:rgba(251,191,76,.12);border-color:var(--amber);color:var(--amber)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-bottom:16px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:18px;min-width:0;box-shadow:var(--shadow)}
.title{color:var(--mute);font-size:12px;letter-spacing:.04em;text-transform:uppercase;margin-bottom:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.big{font-size:27px;font-weight:650;font-variant-numeric:tabular-nums}
.flex{display:flex;align-items:center;gap:16px}
.ring{width:88px;height:88px;flex:none;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--c) calc(var(--p)*1%),var(--line) 0)}
.ring b{width:70px;height:70px;border-radius:50%;background:var(--panel);display:grid;place-items:center;font-size:17px;font-variant-numeric:tabular-nums}
.spark{display:block;width:100%;height:46px;margin-top:12px}
.cores{display:flex;gap:6px;height:84px}
.core{flex:1;background:var(--line);border-radius:7px;display:flex;align-items:flex-end;overflow:hidden}
.core i{display:block;width:100%;background:linear-gradient(var(--violet),var(--blue));transition:height .5s}
.row{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px solid var(--line)}.row:last-child{border:0}
.row span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--mute)}
.bar{height:6px;background:var(--line);border-radius:4px;overflow:hidden;min-width:80px;margin-top:5px}.bar i{display:block;height:100%;border-radius:4px}
#tools{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
input[type=text],input[type=number],select{background:var(--panel);color:inherit;border:1px solid var(--line);border-radius:10px;padding:9px 13px;font:inherit}
input[type=text]{width:300px;max-width:100%}input[type=number]{width:96px}
input:focus,select:focus{outline:2px solid var(--blue);outline-offset:0}
.btn{background:var(--panel);color:inherit;border:1px solid var(--line);border-radius:10px;padding:8px 14px;cursor:pointer;font:inherit}
.btn:hover{background:var(--panel2)}.btn.on{background:var(--amber);border-color:var(--amber);color:#111}
.btn.danger{color:var(--red)}
.seg{display:inline-flex;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:3px}
.seg button{background:none;border:0;color:var(--mute);font:inherit;padding:6px 14px;border-radius:8px;cursor:pointer}
.seg button.on{background:var(--blue);color:#fff}
.wrap{overflow-x:auto;padding:6px 14px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
td,th{padding:10px 10px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
tr:last-child td{border:0}
th{color:var(--mute);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.04em}th span{cursor:pointer}
tbody tr:hover td{background:var(--panel2)}
tr.grp td{background:var(--panel2);font-weight:600;color:var(--blue)}
.star{cursor:pointer;color:var(--amber);width:28px}
.tag{padding:2px 9px;border-radius:20px;font-size:11px;background:var(--panel2);color:var(--mute)}.tag.ok{background:rgba(52,211,153,.15);color:var(--green)}.tag.info{background:rgba(91,140,255,.15);color:var(--blue)}.tag.bad{background:rgba(255,107,120,.15);color:var(--red)}
.kill{background:rgba(255,107,120,.12);color:var(--red);border:0;border-radius:8px;padding:5px 11px;cursor:pointer;font:inherit;font-size:12px}.kill:hover{background:var(--red);color:#fff}
.chead{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.chart{display:flex;gap:8px;height:160px}
.ylab{width:76px;white-space:nowrap;display:flex;flex-direction:column;justify-content:space-between;text-align:right;font-size:11px;color:var(--mute);padding:0 2px}
.plot{position:relative;flex:1;cursor:crosshair}
.plot svg{display:block;width:100%;height:100%}
.hl{position:absolute;top:0;bottom:0;width:1px;background:var(--mute);opacity:.6;display:none;pointer-events:none}
.hd{position:absolute;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;border:2px solid var(--panel);display:none;pointer-events:none}
.tip{position:absolute;top:-6px;display:none;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:7px 10px;font-size:12px;white-space:nowrap;pointer-events:none;z-index:2;box-shadow:var(--shadow)}
.plot.on .hl,.plot.on .hd,.plot.on .tip{display:block}
.xlab{display:flex;justify-content:space-between;padding-left:84px;margin-top:6px;font-size:11px;color:var(--mute)}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:16px;align-items:start}.grid2 .card{margin:0!important}
.devs{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin-bottom:16px}
.verdict{display:flex;align-items:center;gap:18px;margin-bottom:16px;border-left:6px solid var(--c)}
.verdict .vi{width:54px;height:54px;border-radius:16px;display:grid;place-items:center;font-size:26px;background:color-mix(in srgb,var(--c) 18%,transparent);color:var(--c);flex:none}
.verdict h3{margin:0;font-size:20px}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.chip{padding:3px 11px;border-radius:20px;background:var(--panel2);font-size:12.5px;color:var(--mute)}
.dev .head{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
.dev .head b{font-size:16px}
.badge{padding:3px 12px;border-radius:20px;font-size:12px;font-weight:600;background:color-mix(in srgb,var(--c) 18%,transparent);color:var(--c)}
.dev .ring{width:104px;height:104px}.dev .ring b{width:84px;height:84px;font-size:22px}
.dev .sub{font-size:12px;color:var(--mute);margin-top:2px}
.adv{border-left:5px solid var(--c);margin-bottom:12px}
.adv h4{margin:0 0 8px;font-size:15.5px}
.adv .why{margin:10px 0 6px;color:var(--mute)}
.adv ul{margin:6px 0 0;padding-left:20px}.adv li{margin:3px 0}
.sechead{display:flex;align-items:baseline;gap:10px;margin:22px 0 12px}.sechead h3{margin:0;font-size:17px}
.fan{display:grid;grid-template-columns:150px 1fr 92px;gap:12px;align-items:center;padding:7px 0}
.set h3{margin:0 0 6px;font-size:15px}.set p{margin:0 0 12px;font-size:12.5px}
.opt{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid var(--line)}.opt:last-child{border:0}
.sw{position:relative;width:42px;height:24px;flex:none}.sw input{opacity:0;position:absolute;inset:0;margin:0;cursor:pointer;z-index:1}
.sw i{position:absolute;inset:0;background:var(--line);border-radius:12px;transition:.2s}
.sw i:after{content:"";position:absolute;left:3px;top:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:.2s}
.sw input:checked+i{background:var(--blue)}.sw input:checked+i:after{left:21px}
.btns{display:flex;gap:10px;flex-wrap:wrap}
#toast{position:fixed;right:22px;bottom:22px;background:var(--panel2);border:1px solid var(--line);border-radius:12px;padding:12px 18px;box-shadow:var(--shadow);opacity:0;transform:translateY(8px);transition:.25s;pointer-events:none;z-index:9}
#toast.on{opacity:1;transform:none}#toast.err{border-color:var(--red);color:var(--red)}
@media(max-width:860px){body{display:block}aside{width:auto;height:auto;position:static;flex-direction:row;overflow-x:auto;padding:12px}.brand,.ver{display:none}nav{display:flex;gap:4px}nav button{width:auto;white-space:nowrap}main{padding:16px}}
</style>
<aside>
<div class="brand"><div class="logo"><svg viewBox="0 0 24 24"><path d="M3 13h4l3-8 4 15 3-7h4"/></svg></div><div><b>PC Monitor</b><span id="host">...</span></div></div>
<nav id="nav"></nav><div class="ver" id="ver"></div>
</aside>
<main>
<div class="top"><h2 id="pageTitle">Процессы</h2><div class="pills"><span class="pill" id="statusPill"><i></i><span>Загрузка...</span></span><span class="pill" id="srcPill"></span><button class="icon" id="themeBtn" title="Сменить тему"></button></div></div>
<div id="alert"></div>
<div id="cards"></div>
<div id="tools"><input type="text" id="q" placeholder="Поиск процесса или PID"><label class="muted"><input type="checkbox" id="group" style="margin-right:6px">Группировать одинаковые</label><button class="btn" id="pause">Пауза списка</button></div>
<div class="card wrap" id="view">Сбор данных...</div>
</main>
<div id="toast"></div>
<script>
const $=id=>document.getElementById(id);
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const ls=k=>{try{return localStorage.getItem(k)}catch(e){return null}};
const lsSet=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
const size=b=>{if(b==null)return "—";const u=["Б","КБ","МБ","ГБ","ТБ"];let i=0;while(b>=1024&&i<4){b/=1024;i++}return b.toFixed(i?1:0)+" "+u[i]};
const num=v=>{const n=parseFloat(String(v).replace(",","."));return isNaN(n)?null:n};
const color=(p,warn=60,crit=85)=>p>=crit?"var(--red)":p>=warn?"var(--amber)":"var(--green)";
const TOKEN="__TOKEN__";
const ICONS={ovw:"M3 3h6v6H3zM11 3h6v6h-6zM3 11h6v6H3zM11 11h6v6h-6z",proc:"M3 5h14M3 10h14M3 15h14",hist:"M3 16l4-5 3 3 6-9",sens:"M8 3a2 2 0 0 1 4 0v8a4 4 0 1 1-4 0z",disk:"M3 6c0-1.7 3-3 7-3s7 1.3 7 3-3 3-7 3-7-1.3-7-3zM3 6v8c0 1.7 3 3 7 3s7-1.3 7-3V6",start:"M10 3v7M5.5 6a6 6 0 1 0 9 0",net:"M3 7h13l-3-3M17 13H4l3 3",sys:"M3 4h14v9H3zM7 17h6M10 13v4",set:"M4 6h12M4 14h12M8 4v4M12 12v4"};
const TABS=[["ovw","Обзор"],["proc","Процессы"],["hist","История"],["sens","Датчики"],["disk","Диски"],["start","Автозагрузка"],["net","Соединения"],["sys","О компьютере"],["set","Настройки"]];
const STATIC=["start","sys","set"];
let data=null,info={},meta={},tab="ovw",sortKey="cpu",desc=true,frozen=null,online=true,timer;
let grouped=ls("group")=="1",range=+ls("range")||6,extra={},past=[],pastAt=0,logTick=0;
let pinned=[];try{pinned=JSON.parse(ls("pinned"))||[]}catch(e){}
const hist={cpu:[],mem:[],net:[],disk:[]};
const charts={};

/* тема */
function applyTheme(){const t=ls("theme")||"auto",light=t=="light"||(t=="auto"&&matchMedia("(prefers-color-scheme: light)").matches);
 document.documentElement.dataset.theme=light?"light":"dark";$("themeBtn").textContent=light?"☾":"☀"}
$("themeBtn").onclick=()=>{lsSet("theme",document.documentElement.dataset.theme=="light"?"dark":"light");applyTheme();if(tab=="set")render()};
applyTheme();

/* общие помощники */
let toastTimer;
function toast(text,bad){const t=$("toast");t.textContent=text;t.className="on"+(bad?" err":"");clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.className="",2600)}
async function post(path,body){try{const r=await fetch(path,{method:"POST",headers:{"X-Token":TOKEN},body:JSON.stringify(body||{})});
 if(r.status==403){toast("Программа перезапускалась: обнови страницу (F5)",true);return null}
 return await r.json()}catch(e){toast("Нет связи с программой",true);return null}}
const S=()=>(data&&data.settings)||(meta&&meta.settings)||{cpu_temp:85,gpu_temp:85,disk_temp:55};
const table=(head,rows)=>`<table><thead><tr>${head.map(h=>`<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table>`;
const row=cells=>`<tr>${cells.map(c=>`<td>${esc(c)}</td>`).join("")}</tr>`;
const bar=(p,warn,crit)=>`<div class="bar"><i style="width:${Math.min(p,100)}%;background:${color(p,warn,crit)}"></i></div>`;
const card=(t,body)=>`<div class="card"><div class="title">${esc(t)}</div>${body}</div>`;
const ring=(p,c,label)=>`<div class="ring" style="--p:${p||0};--c:${c}"><b>${esc(label)}</b></div>`;
function spark(a,c,max){if(a.length<2)return"";const m=max||Math.max(...a,1024),pts=a.map((v,i)=>`${(i*300/59).toFixed(1)},${(46-Math.min(v/m,1)*42).toFixed(1)}`).join(" ");
 return `<svg class="spark" viewBox="0 0 300 48" preserveAspectRatio="none"><polygon fill="${c}" opacity=".16" points="0,48 ${pts} ${((a.length-1)*300/59).toFixed(1)},48"/><polyline fill="none" stroke="${c}" stroke-width="2" points="${pts}"/></svg>`}

/* меню */
function nav(){$("nav").innerHTML=TABS.map(([k,v])=>`<button data-t="${k}" class="${k==tab?"on":""}"><svg viewBox="0 0 20 20"><path d="${ICONS[k]}"/></svg>${v}</button>`).join("");
 $("pageTitle").textContent=(TABS.find(t=>t[0]==tab)||[])[1]||"";
 $("tools").style.display=tab=="proc"?"":"none";$("cards").style.display=tab=="proc"?"":"none"}
$("nav").onclick=e=>{const b=e.target.closest("button");if(!b)return;tab=b.dataset.t;nav();render();
 if(tab=="hist")loadPast();if(tab=="disk")loadExtra("health");if(tab=="start")loadExtra("startup");if(tab=="set")loadExtra("autostart")};
async function loadExtra(path){try{extra[path]=await(await fetch("/"+path)).json()}catch(e){extra[path]=null}render()}
async function loadPast(){pastAt=Date.now();try{past=await(await fetch("/history")).json()}catch(e){}if(tab=="hist")render()}

/* верхняя панель */
function header(){const d=data,s=S();let c="var(--green)",t="Всё в порядке",warn="",bad=false;
 if(!online){c="var(--red)";t="Нет связи с программой";warn="Нет связи с программой. Она запущена? Значок должен быть в трее.";bad=true}
 else if(d&&d.alarm){c="var(--red)";t="Перегрев";warn="Перегрев: "+d.alarm;bad=true}
 else if(d&&d.temps_lost){c="var(--amber)";t="Нет данных о температуре";warn="Температуры пропали. Перезапусти программу от администратора."}
 else if(d&&d.temps.cpu==null&&d.temps.gpu==null){c="var(--amber)";t="Температуры недоступны"}
 else if(d&&(d.advice||[]).some(x=>x.level=="bad")){c="var(--red)";t="Нужно внимание"}
 else if(d&&(d.advice||[]).some(x=>x.level=="warn")){c="var(--amber)";t="Есть замечания"}
 $("statusPill").style.setProperty("--c",c);$("statusPill").lastChild.textContent=t;
 $("alert").style.display=warn?"block":"none";$("alert").className=bad?"":"warn";$("alert").textContent=warn;
 $("srcPill").textContent=d&&d.sensor_source?"Датчики: "+d.sensor_source:"Датчики: нет";
 $("host").textContent=info["Компьютер"]||"";$("ver").textContent=meta.version?`Версия ${meta.version}${meta.admin?" · администратор":""}`:"";
 document.title=bad&&online&&d&&d.alarm?"ПЕРЕГРЕВ! PC Monitor":"PC Monitor"}

/* обзор */
function zone(t,thr,step){if(t==null)return["Нет данных","var(--mute)"];
 if(t>=thr)return["Перегрев","var(--red)"];if(t>=thr-step)return["Жарко","var(--red)"];if(t>=thr-2*step)return["Тепло","var(--amber)"];return["Норма","var(--green)"]}
function dev(title,name,t,thr,step,rows,note){const[z,c]=zone(t,thr,step);
 return `<div class="card dev" style="--c:${c}"><div class="head"><div><b>${esc(title)}</b><div class="sub">${esc(name||"")}</div></div><span class="badge">${z}</span></div>
 <div class="flex">${ring(t==null?0:Math.min(100,t/110*100),c,t==null?"—":Math.round(t)+"°")}<div style="flex:1;min-width:0">${rows.filter(Boolean).map(r=>`<div class="row"><span>${esc(r[0])}</span><b>${esc(r[1])}</b></div>`).join("")}</div></div>${note?`<p class="muted" style="margin:12px 0 0;font-size:12.5px">${esc(note)}</p>`:""}</div>`}
function overview(){const d=data,s=S(),sm=d.summary||{},adv=d.advice||[];if(!sm.cpu)return"<p class='muted'>Собираю данные...</p>";
 const zs=[["Процессор",sm.cpu.temp,s.cpu_temp,10],["Видеокарта",sm.gpu.temp,s.gpu_temp,10],...(sm.disks||[]).map(k=>["Диск "+k.name,k.temp,s.disk_temp,8])];
 const hotNames=zs.filter(([n,t,thr,st])=>t!=null&&t>=thr-st).map(z=>z[0]);
 const bad=adv.filter(a=>a.level=="bad").length+zs.filter(([n,t,thr])=>t!=null&&t>=thr).length,warn=adv.filter(a=>a.level=="warn").length;
 const [vc,vi,vt,vs]=bad?["var(--red)","!","Нужно внимание",`Серьёзных проблем: ${bad}`+(warn?`, замечаний: ${warn}`:"")]:warn?["var(--amber)","!","Есть замечания",`Замечаний: ${warn}`]:hotNames.length?["var(--amber)","!","Есть замечания","Жарко: "+hotNames.join(", ")]:["var(--green)","✓","Всё в порядке",d.warmup?"Идёт сбор данных, советы уточнятся через пару минут":"Температуры и нагрузка в норме"];
 const chips=[sm.cpu.temp!=null?"Процессор "+Math.round(sm.cpu.temp)+" °C":null,sm.gpu.temp!=null?"Видеокарта "+Math.round(sm.gpu.temp)+" °C":null,"Нагрузка "+Math.round(d.cpu)+"%","Память "+Math.round(d.mem.percent)+"%"].filter(Boolean);
 let h=`<div class="card verdict" style="--c:${vc}"><div class="vi">${vi}</div><div><h3>${vt}</h3><div class="muted">${vs}</div><div class="chips">${chips.map(c=>`<span class="chip">${esc(c)}</span>`).join("")}</div></div></div><div class="devs">`;
 h+=dev("Процессор",sm.cpu.name,sm.cpu.temp,s.cpu_temp,10,[["Нагрузка",Math.round(sm.cpu.load)+"%"],sm.cpu.freq?["Частота",Math.round(sm.cpu.freq)+" МГц"]:null,sm.cpu.power!=null?["Мощность",sm.cpu.power.toFixed(1)+" Вт"]:null],sm.cpu.temp==null?"Нет датчика температуры":"");
 if(sm.gpu.name||sm.gpu.temp!=null)h+=dev("Видеокарта",sm.gpu.name,sm.gpu.temp,s.gpu_temp,10,[sm.gpu.load!=null?["Загрузка",Math.round(sm.gpu.load)+"%"]:null,sm.gpu.mem_total?["Видеопамять",Math.round(sm.gpu.mem_used)+" из "+Math.round(sm.gpu.mem_total)+" МБ"]:null,sm.gpu.fan_pct!=null?["Вентилятор",Math.round(sm.gpu.fan_pct)+"%"]:null,sm.gpu.power!=null?["Мощность",sm.gpu.power.toFixed(0)+" Вт"]:null],sm.gpu.temp==null?"Нет датчика температуры":"");
 const dr=(sm.disks||[]).length?sm.disks:[];
 h+=dr.map(k=>{const hl=(sm.health||[]).find(x=>x.name&&(k.name.toLowerCase().includes(x.name.toLowerCase())||x.name.toLowerCase().includes(k.name.toLowerCase())));
  const ru={Healthy:"Исправен",Warning:"Внимание",Unhealthy:"Неисправен"};
  return dev("Диск",k.name,k.temp,s.disk_temp,8,[hl?["Состояние",ru[hl.health]||hl.health]:null,hl&&hl.wear!=null?["Износ",hl.wear+"%"]:null,hl&&hl.hours!=null?["Часы работы",hl.hours]:null],hl?"":"Состояние диска недоступно: нужны права администратора")}).join("");
 h+=`<div class="card"><div class="title">Память</div><div class="flex">${ring(d.mem.percent,color(d.mem.percent,70,88),Math.round(d.mem.percent)+"%")}<div class="muted">${size(d.mem.used)} из ${size(d.mem.total)}<br>подкачка ${d.swap.percent}%</div></div></div></div>`;
 const fans=sm.fans||[];
 h+=`<div class="sechead"><h3>Вентиляторы</h3></div><div class="card">`+(fans.length?fans.map(f=>{const top=Math.max(f.max||0,f.rpm,1500);return `<div class="fan"><span>${esc(f.name)}${f.gpu?" (видеокарта)":""}</span><div class="bar" style="margin:0"><i style="width:${Math.min(100,f.rpm/top*100)}%;background:var(--blue)"></i></div><b style="text-align:right">${Math.round(f.rpm)} об/мин</b></div>`}).join(""):"<p class='muted' style='margin:0'>Датчики оборотов недоступны. Они есть не у всех материнских плат.</p>")+`</div>`;
 h+=`<div class="sechead"><h3>Советы</h3><span class="muted">только по измеренным данным</span></div>`;
 h+=adv.length?adv.map(a=>{const c=a.level=="bad"?"var(--red)":a.level=="warn"?"var(--amber)":"var(--blue)";
  return `<div class="card adv" style="--c:${c}"><h4>${esc(a.title)}</h4>${a.facts.length?`<div class="chips">${a.facts.map(f=>`<span class="chip">${esc(f)}</span>`).join("")}</div>`:""}<div class="why">${esc(a.why)}</div><b>Что сделать</b><ul>${a.todo.map(t=>`<li>${esc(t)}</li>`).join("")}</ul></div>`}).join(""):`<div class="card"><b style="color:var(--green)">Замечаний нет.</b> <span class="muted">${d.warmup?"Данных пока мало, советы уточнятся через пару минут.":"Если что-то изменится, совет появится здесь."}</span></div>`;
 return h}

/* карточки */
const tline=(name,v,warn)=>`<div class="row"><span>${esc(name)}</span><b style="color:${v==null?"var(--mute)":color(v,warn-15,warn)}">${v==null?"—":Math.round(v)+" °C"}</b></div>`;
function cards(){const d=data,m=d.mem,s=S();
 let a=card("Процессор",`<div class="flex">${ring(d.cpu,"var(--blue)",Math.round(d.cpu)+"%")}<div class="muted">${d.freq?Math.round(d.freq)+" МГц<br>":""}процессов: ${d.processes.length}</div></div>${spark(hist.cpu,"#5b8cff",100)}`)
 +card("Память",`<div class="flex">${ring(m.percent,"var(--violet)",Math.round(m.percent)+"%")}<div class="muted">${size(m.used)} из ${size(m.total)}<br>подкачка ${d.swap.percent}%</div></div>${spark(hist.mem,"#9b7bff",100)}`)
 +card("Сеть",`<div class="big">↓ ${size(d.net.down)}/с</div><div class="muted">↑ ${size(d.net.up)}/с</div>${spark(hist.net,"#34d399")}`)
 +card("Диски",d.disk_io?`<div class="big">${size(d.disk_io.read)}/с</div><div class="muted">чтение · запись ${size(d.disk_io.write)}/с</div>${spark(hist.disk,"#fbbf4c")}`:"<p class='muted'>Нет данных</p>");
 const dt=Object.entries(d.disk_temps||{}),g=d.gpu[0];
 let b=card("Температуры",tline("Процессор",d.temps.cpu,s.cpu_temp)+tline("Видеокарта",d.temps.gpu,s.gpu_temp)+(dt.length?dt.map(([n,v])=>tline(n,v,s.disk_temp)).join(""):tline("Диски",null,s.disk_temp)));
 if(g){const load=num(g.load),u=num(g.mem_used),t=num(g.mem_total),fan=num(g.fan),pw=num(g.power);
  b+=card(g.name,[load!=null?`<div class="row"><span>Загрузка</span><b>${load}%</b></div>`:"",u!=null&&t?`<div class="row"><span>Видеопамять</span><b>${u} из ${t} МБ</b></div>`:"",fan!=null?`<div class="row"><span>Вентилятор</span><b>${fan}%</b></div>`:"",pw!=null?`<div class="row"><span>Мощность</span><b>${pw} Вт</b></div>`:""].join("")||"<p class='muted'>Видеокарта не отдаёт данные</p>")}
 b+=card("Нагрузка по потокам",`<div class="cores">${d.cores.map((v,i)=>`<div class="core" title="Поток ${i+1}: ${v}%"><i style="height:${v}%"></i></div>`).join("")}</div>`);
 const up=Math.floor(d.uptime/60);
 b+=card("Работает без перезагрузки",`<div class="big">${Math.floor(up/60)} ч ${up%60} мин</div>`+(d.battery?`<div class="muted">батарея ${d.battery.percent}% · ${d.battery.plugged?"от сети":"разряжается"}</div>`:""));
 $("cards").innerHTML=`<div class="grid">${a}</div><div class="grid">${b}</div>`}

/* процессы */
function groups(list){const m=new Map();for(const p of list){const g=m.get(p.name);
  if(!g){m.set(p.name,{...p,count:1,users:new Set([p.user])});continue}
  g.count++;g.users.add(p.user);g.cpu=Math.round((g.cpu+p.cpu)*10)/10;g.mem+=p.mem;g.threads+=p.threads;
  if(p.io!=null)g.io=(g.io||0)+p.io;if(p.status=="running")g.status="running"}
 return[...m.values()].map(g=>({...g,user:g.users.size>1?"разные":g.user}))}
function procs(){const q=$("q").value.toLowerCase();
 const found=(frozen||data.processes).filter(p=>!q||p.name.toLowerCase().includes(q)||String(p.pid)==q);
 const list=(grouped?groups(found):found).sort((a,b)=>{const pin=pinned.includes(b.name)-pinned.includes(a.name);if(pin)return pin;
  const x=a[sortKey]??-1,y=b[sortKey]??-1;return(x>y?1:x<y?-1:0)*(desc?-1:1)});
 const cols=[["name","Имя"],["pid","PID"],["cpu","CPU"],["mem","Память"],["io","Ввод-вывод"],["threads","Потоки"],["status","Статус"],["user","Пользователь"]];
 return table(["",...cols.map(([k,v])=>`<span data-sort="${k}">${v}${sortKey==k?(desc?" ▼":" ▲"):""}</span>`),""],
  list.map(p=>`<tr title="${esc(p.exe)}"><td class="star" data-pin="${esc(p.name)}">${pinned.includes(p.name)?"★":"☆"}</td><td><b>${esc(p.name)}</b>${p.count>1?` <span class="tag info">×${p.count}</span>`:""}</td><td class="muted">${p.count>1?"—":p.pid}</td><td>${p.cpu}%${bar(p.cpu*2,30,70)}</td><td>${size(p.mem)}</td><td>${p.io==null?"—":size(p.io)+"/с"}</td><td>${p.threads}</td><td><span class="tag ${p.status=="running"?"ok":""}">${esc(p.status)}</span></td><td class="muted">${esc(p.user)}</td><td>${p.count>1?`<button class="kill" data-open="${esc(p.name)}">Раскрыть</button>`:`<button class="kill" data-kill="${p.pid}" data-created="${p.created}">Завершить</button>`}</td></tr>`))}
async function kill(pid,created,name){if(!confirm(`Завершить ${name} (PID ${pid})? Несохранённые данные пропадут.`))return;
 const r=await post("/kill",{pid,created});if(r)toast(r.message,!r.ok)}

/* графики */
function niceBytes(v){let u=1,k=0;while(v/u>=1024&&k<4){u*=1024;k++}return nice(v/u)*u}
function nice(v){const p=Math.pow(10,Math.floor(Math.log10(v||1))),m=v/p;return(m<=1?1:m<=2?2:m<=5?5:10)*p}
const hm=t=>new Date(t*1000).toLocaleTimeString("ru",{hour:"2-digit",minute:"2-digit"});
const full=t=>new Date(t*1000).toLocaleString("ru",{day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"});
function chart(id,title,i,c,kind,fixedMax){const now=Date.now()/1000;
 const rows=past.filter(r=>r[i]!=null&&r[0]>=now-range*3600).map(r=>({t:r[0],v:r[i],top:r[6]}));
 if(rows.length<2)return card(title,"<p class='muted'>Данных пока мало: точки добавляются каждые 30 секунд, пока программа запущена.</p>");
 const x0=Math.max(now-range*3600,rows[0].t),x1=now,span=x1-x0;
 const vals=rows.map(r=>r.v),max=Math.max(...vals),avg=vals.reduce((a,b)=>a+b,0)/vals.length,last=vals[vals.length-1];
 const top=fixedMax||(kind=="temp"?Math.max(80,Math.ceil(max*1.1/40)*40):kind=="net"?niceBytes(max*1.15||1024):nice(max*1.15||1));
 const fmt=v=>kind=="net"?size(v)+"/с":kind=="temp"?Math.round(v)+" °C":Math.round(v)+"%";
 charts[id]={rows,x0,x1,top,fmt,c};
 const X=t=>((t-x0)/span*1000).toFixed(1),Y=v=>(150-Math.min(v/top,1)*146).toFixed(1);
 const segs=[];let cur=[];for(const r of rows){if(cur.length&&r.t-cur[cur.length-1].t>120){segs.push(cur);cur=[]}cur.push(r)}segs.push(cur);
 let line="",area="";for(const s of segs){const pts=s.map(r=>X(r.t)+" "+Y(r.v));line+="M"+pts.join("L");if(s.length>1)area+="M"+pts.join("L")+`L${X(s[s.length-1].t)} 150L${X(s[0].t)} 150Z`}
 const grid=[0,1,2,3,4].map(k=>`<line x1="0" x2="1000" y1="${(k*37.5).toFixed(1)}" y2="${(k*37.5).toFixed(1)}" stroke="var(--line)" stroke-width="1" vector-effect="non-scaling-stroke"/>`).join("");
 const ylab=[4,3,2,1,0].map(k=>`<span>${fmt(top*k/4)}</span>`).join("");
 const xlab=[0,1,2,3,4].map(k=>`<span>${(range>=24?full:hm)(x0+span*k/4)}</span>`).join("");
 return `<div class="card" style="margin-bottom:16px"><div class="chead"><b>${title}</b><span class="muted">сейчас <b style="color:var(--text)">${fmt(last)}</b> · среднее ${fmt(avg)} · максимум ${fmt(max)}</span></div>
 <div class="chart" data-id="${id}"><div class="ylab">${ylab}</div><div class="plot"><svg viewBox="0 0 1000 150" preserveAspectRatio="none">${grid}<path d="${area}" fill="${c}" opacity=".13"/><path d="${line}" fill="none" stroke="${c}" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg><div class="hl"></div><div class="hd" style="background:${c}"></div><div class="tip"></div></div></div>
 <div class="xlab">${xlab}</div></div>`}
$("view").addEventListener("mousemove",e=>{const p=e.target.closest&&e.target.closest(".plot");
 document.querySelectorAll(".plot.on").forEach(x=>{if(x!==p)x.classList.remove("on")});
 if(!p)return;const c=charts[p.parentElement.dataset.id];if(!c)return;
 const b=p.getBoundingClientRect(),f=Math.min(1,Math.max(0,(e.clientX-b.left)/b.width)),t=c.x0+f*(c.x1-c.x0);
 let r=c.rows[0];for(const q of c.rows)if(Math.abs(q.t-t)<Math.abs(r.t-t))r=q;
 const px=(r.t-c.x0)/(c.x1-c.x0),py=1-Math.min(r.v/c.top,1)*0.973-0.0;
 p.classList.add("on");p.querySelector(".hl").style.left=px*100+"%";
 const d=p.querySelector(".hd");d.style.left=px*100+"%";d.style.top=((150-Math.min(r.v/c.top,1)*146)/150*100)+"%";
 const tip=p.querySelector(".tip");tip.innerHTML=`<b>${esc(c.fmt(r.v))}</b> · ${full(r.t)}`+(r.top?`<br><span class="muted">нагружал: ${esc(r.top)}</span>`:"");
 tip.style[px>.6?"right":"left"]=px>.6?((1-px)*100+2)+"%":(px*100+2)+"%";tip.style[px>.6?"left":"right"]="auto"});
$("view").addEventListener("mouseleave",()=>document.querySelectorAll(".plot.on").forEach(x=>x.classList.remove("on")));
function histTab(){return `<div style="margin-bottom:16px"><div class="seg">${[[1,"1 час"],[6,"6 часов"],[24,"24 часа"]].map(([h,l])=>`<button data-range="${h}" class="${range==h?"on":""}">${l}</button>`).join("")}</div></div>`
 +chart("cpu","Загрузка процессора",1,"#5b8cff","pct",100)+chart("ram","Память",2,"#9b7bff","pct",100)
 +chart("tcpu","Температура процессора",3,"#ff6b78","temp")+chart("tgpu","Температура видеокарты",4,"#fbbf4c","temp")+chart("net","Скорость загрузки из сети",5,"#34d399","net")}

/* диски, автозагрузка, прочее */
function health(){const h=extra.health;if(h===undefined)return"<p class='muted'>Проверяю диски...</p>";
 if(!h||!h.length)return"<p class='muted'>Данных о здоровье дисков нет.</p>";
 const v=(x,u="")=>x==null?"—":x+u,ru={Healthy:"Исправен",Warning:"Внимание",Unhealthy:"Неисправен"};
 return"<p style='margin-top:22px'><b>Здоровье дисков</b> <span class='muted'>прочерк: диск не отдаёт значение</span></p>"+table(["Диск","Тип","Состояние","Температура","Износ","Часы работы","Ошибки чтения / записи"],
  h.map(d=>`<tr><td><b>${esc(d.name)}</b></td><td>${esc(d.type)}</td><td><span class="tag ${d.health=="Healthy"?"ok":"bad"}">${esc(ru[d.health]||d.health)}</span></td>`+[d.temp?d.temp+" °C":"—",v(d.wear,"%"),v(d.hours),v(d.rerr)+" / "+v(d.werr)].map(c=>`<td>${esc(c)}</td>`).join("")+"</tr>"))}
function sensorsTab(){const d=data;if(!d.sensors.length)return"<p>Датчики недоступны. Запусти программу от администратора. Причина записана в errors.log.</p>";
 let rows=[],last=null;for(const s of d.sensors){if(s.hw!==last){rows.push(`<tr class="grp"><td colspan="5">${esc(s.hw||"Общее")}</td></tr>`);last=s.hw}rows.push(row(["",s.type,s.name,s.value,s.max]))}
 return `<p class="muted">Источник: ${esc(d.sensor_source)}</p>`+table(["","Тип","Датчик","Сейчас","Макс."],rows)}
function specs(){const o={...info},model=o["Процессор (модель)"];
 if(model){o["Процессор"]=model.replace(/\((R|TM)\)/gi,"");delete o["Процессор (модель)"]}return Object.entries(o)}
async function copySpecs(btn){const text=specs().filter(([k])=>k!="Компьютер"&&k!="Включен с").map(([k,v])=>k+": "+v).join("\n");
 try{await navigator.clipboard.writeText(text);btn.textContent="Скопировано"}catch(e){prompt("Скопируй вручную (Ctrl+C):",text)}}

/* настройки */
const SET=[
 ["Уведомления","Всплывают рядом с часами. Работают, пока программа запущена, даже если вкладка закрыта.",[
  ["n_heat","bool","Перегрев процессора и видеокарты"],["n_sensors","bool","Пропали данные о температуре"],
  ["n_load","bool","Долгая высокая нагрузка процессора"],["n_ram","bool","Память почти забита"],
  ["n_disk","bool","Диск почти полон"],["n_dtemp","bool","Перегрев диска"],["n_health","bool","Проблемы со здоровьем диска"],
  ["sound","bool","Звуковой сигнал вместе с уведомлением"]]],
 ["Пороги","Значения вне допустимых границ программа поправит сама.",[
  ["cpu_temp","num","Температура процессора, °C",40,110],["gpu_temp","num","Температура видеокарты, °C",40,110],
  ["disk_temp","num","Температура диска, °C",30,80],["cpu_load","num","Загрузка процессора, %",50,100],
  ["cpu_minutes","num","…держится дольше, минут",1,60],["ram_pct","num","Занятость памяти, %",50,99],["disk_pct","num","Заполнение диска, %",50,99]]],
 ["Работа программы","",[["interval","num","Как часто обновлять данные, секунд",1,10]]]];
function settingsTab(){const s=S(),a=extra.autostart;
 const opt=(label,ctrl)=>`<div class="opt"><span>${label}</span>${ctrl}</div>`;
 let h="<div class=\"grid2\">"+SET.map(([t,sub,items])=>`<div class="card set" style="margin-bottom:16px"><h3>${t}</h3>${sub?`<p class="muted">${sub}</p>`:""}`+items.map(([k,type,label,min,max])=>
  opt(label,type=="bool"?`<label class="sw"><input type="checkbox" data-key="${k}" ${s[k]?"checked":""}><i></i></label>`:`<input type="number" data-key="${k}" min="${min}" max="${max}" value="${s[k]}">`)).join("")+"</div>").join("");
 const theme=ls("theme")||"auto";
 h+=`<div class="card set" style="margin-bottom:16px"><h3>Запуск и оформление</h3>`
  +opt("Запускать вместе с Windows",a&&a.supported?`<label class="sw"><input type="checkbox" id="autostart" ${a.enabled?"checked":""}><i></i></label>`:`<span class="muted">${a?"только Windows":"..."}</span>`)
  +opt("Тема",`<div class="seg">${[["auto","Авто"],["dark","Тёмная"],["light","Светлая"]].map(([k,l])=>`<button data-theme="${k}" class="${theme==k?"on":""}">${l}</button>`).join("")}</div>`)+`</div>`;
 h+=`<div class="card set"><h3>Обслуживание</h3><div class="btns" style="margin:12px 0"><button class="btn" data-act="test">Проверить уведомление</button><button class="btn" data-act="reset">Сбросить настройки</button><button class="btn danger" data-act="clear">Очистить историю</button></div>
  <p class="muted">Версия ${esc(meta.version||"")} · ${meta.admin?"запущена от администратора":"без прав администратора"}<br>${meta.os?esc(meta.os)+" · ":""}${meta.portable?"портативный режим (данные на флешке)":"обычный режим"}<br>Данные и журнал ошибок: ${esc(meta.data_dir||"")}</p></div></div>`;
 return h}
$("view").addEventListener("change",async e=>{const el=e.target;
 if(el.id=="autostart"){const r=await post("/autostart",{enable:el.checked});if(r){toast(r.message,!r.ok);if(!r.ok)el.checked=!el.checked;extra.autostart.enabled=el.checked}return}
 const k=el.dataset.key;if(!k)return;
 const r=await post("/settings",{[k]:el.type=="checkbox"?el.checked:num(el.value)});
 if(r){if(data)data.settings=r.settings;meta.settings=r.settings;if(el.type!="checkbox")el.value=r.settings[k];toast(r.message,!r.ok)}});

/* клики в таблице */
$("view").onclick=async e=>{const d=e.target.dataset;
 if(d.sort){desc=sortKey==d.sort?!desc:true;sortKey=d.sort;render()}
 if(d.pin!=null){pinned=pinned.includes(d.pin)?pinned.filter(x=>x!=d.pin):[...pinned,d.pin];lsSet("pinned",JSON.stringify(pinned));render()}
 if(d.kill){const p=(frozen||data.processes).find(p=>p.pid==d.kill&&p.created==d.created);if(p)kill(p.pid,p.created,p.name)}
 if(d.open!=null){$("q").value=d.open;$("group").checked=grouped=false;render()}
 if(d.copy)copySpecs(e.target);
 if(d.range){range=+d.range;lsSet("range",range);render()}
 if(d.theme){lsSet("theme",d.theme);applyTheme();render()}
 if(d.act=="test"){const r=await post("/test-notify");if(r)toast(r.message,!r.ok)}
 if(d.act=="reset"&&confirm("Вернуть все настройки к стандартным?")){const r=await post("/reset-settings");if(r){data.settings=r.settings;meta.settings=r.settings;render();toast(r.message)}}
 if(d.act=="clear"&&confirm("Удалить всю историю графиков?")){const r=await post("/clear-history");if(r){past=[];toast(r.message,!r.ok)}}};
$("q").oninput=()=>render();
$("group").checked=grouped;$("group").onchange=()=>{grouped=$("group").checked;lsSet("group",grouped?"1":"0");render()};
$("pause").onclick=()=>{frozen=frozen?null:data&&data.processes;$("pause").textContent=frozen?"Продолжить":"Пауза списка";$("pause").classList.toggle("on",!!frozen);render()};

/* вывод и обновление */
function render(){if(!data)return;const d=data;let h="";
 if(tab=="ovw")h=overview();
 if(tab=="proc")h=procs();
 if(tab=="hist")h=histTab();
 if(tab=="sens")h=sensorsTab();
 if(tab=="disk")h=table(["Раздел","ФС","Занято","Всего","Заполнен"],d.disks.map(x=>`<tr><td><b>${esc(x.mount)}</b></td><td>${esc(x.fs)}</td><td>${size(x.used)}</td><td>${size(x.total)}</td><td style="width:35%">${x.percent}%${bar(x.percent,75,90)}</td></tr>`))+health();
 if(tab=="net")h=table(["Процесс","PID","Локальный адрес","Удалённый адрес","Статус"],d.connections.map(c=>`<tr><td><b>${esc(c.proc)}</b></td><td class="muted">${esc(c.pid)}</td><td>${esc(c.local)}</td><td>${esc(c.remote)}</td><td><span class="tag ${c.status=="ESTABLISHED"?"ok":"info"}">${esc(c.status)}</span></td></tr>`));
 if(tab=="start"){const a=extra.startup;h=!a?"<p class='muted'>Загружаю...</p>":!a.length?"<p class='muted'>Список пуст или недоступен.</p>":"<p class='muted'>Только просмотр. Отключить: Диспетчер задач → Автозагрузка приложений. Службы и задачи планировщика здесь не показаны.</p>"+table(["Программа","Включена","Откуда","Команда"],a.map(x=>`<tr><td><b>${esc(x.name)}</b></td><td><span class="tag ${x.enabled?"ok":""}">${x.enabled?"да":"нет"}</span></td><td class="muted">${esc(x.where)}</td><td class="muted">${esc(x.command)}</td></tr>`))}
 if(tab=="sys")h=`<p><button class="btn" data-copy="1">Копировать характеристики</button></p>`+table(["Параметр","Значение"],specs().map(([k,v])=>`<tr><td class="muted">${esc(k)}</td><td style="white-space:normal">${esc(v)}</td></tr>`));
 if(tab=="set"){$("view").className="";$("view").innerHTML=settingsTab();return}
 $("view").className=tab=="hist"||tab=="ovw"?"":"card wrap";$("view").innerHTML=h}
async function tick(){clearTimeout(timer);if(document.hidden)return;
 try{const r=await(await fetch("/api")).json();info=r.info;meta=r.meta;online=true;
  if(r.data.cpu!=null){data=r.data;const v={cpu:data.cpu,mem:data.mem.percent,net:data.net.down,disk:data.disk_io?data.disk_io.read+data.disk_io.write:0};
   for(const k in v){hist[k].push(v[k]);if(hist[k].length>60)hist[k].shift()}
   cards();header();
   if(!STATIC.includes(tab)&&!(tab=="proc"&&frozen)){if(tab=="hist"){if(Date.now()-pastAt>30000)loadPast()}else render()}}
 }catch(e){online=false;header()}
 timer=setTimeout(tick,Math.max(1,(S().interval||2))*1000)}
document.addEventListener("visibilitychange",()=>{if(!document.hidden)tick()});
nav();tick();
</script></html>"""
