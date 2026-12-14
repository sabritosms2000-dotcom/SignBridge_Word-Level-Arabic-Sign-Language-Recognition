"""SignBridge AI desktop app.
Install:  pip install pywebview opencv-python numpy faster-whisper cryptography
Run:      python signbridge.py            (desktop app)
          python signbridge.py --mobile   (open it from a phone on the same Wi-Fi)
Put beside this file: my_model.py, karsl502_labels.csv, KArSL_one_signer/ (or signs/), KArSL_avatar/, xslt-polyfill.min.js
(my_model.py also needs landmarkers/ and models/final/)."""
import base64
import csv
import datetime
import importlib
import io
import ipaddress
import json
import secrets
import socket
import ssl
import sys
import threading
import wave
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

if sys.stdout is None or sys.stderr is None:        # windowed .exe has no console: log to a file
    sys.stdout = sys.stderr = open(Path(sys.executable).parent / "signbridge.log", "w",
                                   encoding="utf-8", errors="replace", buffering=1)

HTML = r'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>SignBridge AI</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@700&family=IBM+Plex+Sans+Arabic:wght@300;500&display=swap" rel="stylesheet">
<style>
:root{box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px);--bg:#f7f2f5;--card:#fff;--ink:#2a1532;--mute:#75617c;--gold:#8c6a2c;--line:#8c6a2c44}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#190d21;--card:#251531;--ink:#f5edf4;--mute:#b9a6c0;--gold:#dcbc7e;--line:#dcbc7e44}}
:root[data-theme=dark]{color-scheme:dark;--bg:#190d21;--card:#251531;--ink:#f5edf4;--mute:#b9a6c0;--gold:#dcbc7e;--line:#dcbc7e44}
*{box-sizing:inherit}[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font:300 16px/1.8 'IBM Plex Sans Arabic',Tahoma,sans-serif}
header,main{max-width:1150px;margin:auto;padding:16px}
header,nav,.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
header{justify-content:space-between;border-bottom:1px solid var(--line)}
h1,h2,.brand{font-family:Amiri,serif;margin:0 0 10px;color:var(--gold)}
nav a{color:var(--mute);text-decoration:none;padding:2px 8px}nav a.on,.row .on{background:var(--gold);color:var(--bg)}
.row{margin-block:10px}
button,select{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:20px;padding:5px 16px;cursor:pointer}
.cols{display:grid;gap:22px;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));align-items:start}
.box,textarea,input[type=search]{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:14px;padding:14px;width:100%;font:inherit}
.screen{position:relative;aspect-ratio:4/3;display:grid;place-items:center;overflow:hidden;font:700 36px Amiri,serif;color:var(--gold);text-align:center}
video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scaleX(-1)}
.guide{position:absolute;width:45%;height:72%;border:2px dashed var(--gold);border-radius:200px 200px 10px 10px;opacity:.6}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(125px,1fr));gap:8px;max-height:480px;overflow-y:auto;padding:12px;background:var(--card);border:1px solid var(--line);border-radius:14px;align-content:start}
.grid button{border-radius:12px;padding:8px 12px;color:var(--ink);text-align:center;line-height:1.4}
.grid button.on{background:var(--gold);color:var(--bg);border-color:var(--gold)}
.dictCols{display:grid;gap:22px;grid-template-columns:minmax(280px,1fr) minmax(320px,1.1fr);align-items:start}
p{color:var(--mute)}
header{max-width:1500px}
main{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:22px;max-width:1500px;align-items:start}
main.big{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr)}
main.solo{grid-template-columns:1fr}
#avatarBox{position:sticky;top:8px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px}
#avatarBox .row{justify-content:space-between;margin:0}
#avatar{width:100%;height:560px;border:0;border-radius:10px;background:#fff}
@media(max-width:900px){main,main.big{grid-template-columns:1fr}#avatarBox{position:static}}
.composer{display:flex;gap:10px;align-items:flex-end}
.composer textarea,#recbar{flex:1;min-width:0;border-radius:26px;min-height:52px}
.composer textarea{resize:none}
#recbar{display:flex;gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);padding:4px 12px}
#recbar button{background:none;border:0;padding:4px}
.composer svg{width:24px;height:24px;fill:currentColor;display:block}
#fab{width:52px;height:52px;flex:none;border-radius:50%;padding:14px;background:var(--gold);color:var(--bg)}
.dot{width:10px;height:10px;border-radius:50%;background:#e5484d;animation:blink 1s infinite}
@keyframes blink{50%{opacity:.2}}
#wave{flex:1;height:32px;display:flex;align-items:center;justify-content:flex-end;gap:2px;overflow:hidden}
#wave b{width:3px;flex:none;border-radius:2px;background:var(--gold)}
#log audio{width:100%;height:36px}
#log{min-height:220px;max-height:420px;overflow:auto;margin-bottom:10px}
.msg{border-bottom:1px solid var(--line);padding:6px 0}.msg button{display:block;font-size:14px}
#avatarBox.off{position:fixed;top:-10000px;width:380px}
#pbox{position:sticky;top:12px}
@media(max-width:800px){.dictCols{grid-template-columns:1fr}#pbox{order:-1;position:static}}
@media(max-width:600px){header,main{padding:10px}header{justify-content:center}nav{width:100%;justify-content:center;order:3}
h1{font-size:28px!important}#avatarBox{order:-1}#avatar{height:320px}#log{min-height:120px;max-height:260px}
.screen{aspect-ratio:3/4}#player.screen{aspect-ratio:4/3}button,select{min-height:42px}}
</style></head><body>
<header><div class="brand">SignBridge AI</div>
<nav><a href="#sign" data-en="Sign">أشِر</a><a href="#chat" data-en="Conversation">محادثة</a><a href="#dict" data-en="Dictionary">القاموس</a><a href="#about" data-en="About">عن التطبيق</a></nav>
<div class="row"><button id="lang">English</button><button id="theme" aria-label="theme">☀</button></div></header>
<main>
<div id="content">
<h1 data-en="So every voice is heard" style="text-align:center;font-size:clamp(36px,6vw,60px)">ليُسمَع كلُّ صوت</h1>
<section id="sign"><div class="cols">
 <div id="cam"><div class="box screen"><video id="video" autoplay playsinline muted></video><div class="guide"></div><span id="live"></span></div>
  <div class="row"><button id="camBtn" data-en="Camera on/off">تشغيل / إيقاف الكاميرا</button><button id="sim" data-en="Simulate a sign">حاكِ إشارة</button></div>
  <p id="note" data-en="Demo: recognition is simulated, no model is connected.">عرض تجريبي: التعرف محاكاة ولا يوجد نموذج متصل.</p></div>
 <div id="result"><div class="box"><div class="row" id="words"></div>
  <div id="altsBox" hidden><p data-en="Other suggestions">الاقتراحات الأخرى</p><div class="row" id="alts"></div></div>
  <div class="row"><button id="speak" data-en="Speak sentence">انطق الجملة</button><button id="undo" data-en="Undo">تراجع</button><button id="clear" data-en="Clear">مسح</button><button id="send" data-en="Send">أرسل</button></div>
  <label><input type="checkbox" id="auto"> <span data-en="Speak each word">انطق كل كلمة</span></label></div></div>
</div></section>
<section id="chat"><h1 data-en="Deaf and hearing conversation">محادثة بين أصم وسامع</h1><div class="cols"><div id="left"></div><div id="right"><div class="box" id="log" aria-live="polite"></div>
 <div id="tbox"><div class="composer">
  <textarea id="text" rows="1"></textarea>
  <div id="recbar" hidden><button id="trash" type="button" aria-label="إلغاء التسجيل"><svg viewBox="0 0 24 24"><path d="M9 3h6l1 2h4v2H4V5h4zM6 9h12l-1 12H7z"/></svg></button><i class="dot"></i><span id="time" dir="ltr">0:00</span><div id="wave" dir="ltr"></div></div>
  <button id="fab" type="button" aria-label="تسجيل صوتي"><svg id="icMic" viewBox="0 0 24 24"><path d="M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.9V21h2v-3.1a7 7 0 0 0 6-6.9z"/></svg><svg id="icSend" viewBox="0 0 24 24" hidden><path d="M3 20l18-8L3 4v6l12 2-12 2z"/></svg></button>
 </div><div class="row" id="examples"></div><p id="micNote"></p></div>
</div></div></section>
<section id="dict"><h1 data-en="Sign dictionary">قاموس الإشارات</h1>
 <div class="dictCols">
  <div id="dictRight"><input type="search" id="search" aria-label="search"><div class="row" id="cats"></div><p id="count"></p><div class="grid" id="grid"></div></div>
  <div id="pbox"><div class="box screen" id="player">▶</div><div class="row"><button id="replay" data-en="Replay">إعادة</button><span data-en="Speed">السرعة</span><select id="speed"><option>1</option><option selected>0.75</option><option>0.5</option></select></div></div>
 </div></section>
<section id="about"><h1 data-en="About">عن التطبيق</h1>
 <p data-en="An Arabic sign language translator, in both directions.">مترجم لغة الإشارة العربية في الاتجاهين.</p>
 <h2 data-en="How it works">كيف يعمل</h2><p data-en="The camera captures a sign, the trained model recognizes it, and the sentence is spoken. Typed or spoken text appears in the conversation, and the avatar can sign it.">تلتقط الكاميرا الإشارة، ويتعرف عليها النموذج المدرَّب، ثم تُنطق الجملة. والنص المكتوب أو المنطوق يظهر في المحادثة، ويقدر الأفاتار يقلّده.</p>
 <h2 data-en="Accuracy">الدقة</h2><p data-en="To be added after testing our model.">تُضاف بعد اختبار نموذجنا.</p></section>
</div>
<aside id="avatarBox" class="off"><div class="row"><h2 data-en="Signing avatar">الأفاتار</h2><button id="big" data-en="Enlarge">تكبير</button></div>
 <p id="avStatus" data-en="Loading the avatar...">جارٍ تحميل الأفاتار...</p><iframe id="avatar" title="avatar"></iframe></aside>
</main>
<script>
const $=i=>document.getElementById(i),all=s=>document.querySelectorAll(s);
let en=false,words=[],opts=[],active=-1,n=0,timer,stream,cat=0;
const t=(a,e)=>en?e:a;
const make=(label,fn,parent)=>{const b=document.createElement('button');b.textContent=label;b.onclick=fn;parent.append(b);return b};
function say(s){if(!s||!window.speechSynthesis)return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(s);u.lang='ar-EG';speechSynthesis.speak(u)}
function log(who,s){const p=document.createElement('div');p.textContent=who+': '+s;$('log').append(p)}
function stop(){stream&&stream.getTracks().forEach(x=>x.stop());stream=null;$('video').srcObject=null}
function show(){let id=location.hash.slice(1);if(!$(id)||!$(id).matches('section'))id='sign';stop();
 all('section').forEach(s=>s.hidden=s.id!==id);all('nav a').forEach(a=>a.classList.toggle('on',a.hash==='#'+id));
 const c=id==='chat';$('send').hidden=!c;
 if(c)$('left').append($('cam'),$('result'));
 else $('sign').firstElementChild.append($('cam'),$('result'))}
const alts=['السلام عليكم','أنا','أحتاج','مساعدة','طبيب','صديق','شكراً'];
function draw(){$('words').textContent=words.length?'':t('لم تُترجم أي إشارة بعد.','No sign translated yet.');
 opts.length=words.length;if(active>=words.length)active=words.length-1;
 words.forEach((w,i)=>{const b=make(w,()=>{active=i;draw()},$('words'));if(i===active)b.className='on'});
 const list=(active>=0&&opts[active])?opts[active]:[];$('altsBox').hidden=!list.length;$('alts').textContent='';
 list.forEach(opt=>{const b=make(opt,()=>{words[active]=opt;$('live').textContent=opt;draw()},$('alts'));if(opt===words[active])b.className='on'})}
$('sim').onclick=()=>{const w=alts[n++%alts.length];opts[words.length]=alts.slice(0,5);active=words.length;words.push(w);$('live').textContent=w;draw();if($('auto').checked)say(w)};
$('speak').onclick=()=>say(words.join(' '));
$('undo').onclick=()=>{words.pop();draw()};
$('clear').onclick=()=>{words=[];$('live').textContent='';draw()};
$('send').onclick=()=>{if(!words.length)return;const s=words.join(' ');log(t('الأصم','Deaf'),s);say(s);words=[];draw()};
$('camBtn').onclick=async()=>{if(stream)return stop();try{stream=await navigator.mediaDevices.getUserMedia({video:true});$('video').srcObject=stream}catch(e){$('note').textContent=t('الكاميرا غير متاحة هنا.','Camera is not available here.')}};
function play(){clearInterval(timer);const list=$('text').value.trim().split(/\s+/).filter(Boolean);if(!list.length)return;let i=0;
 const step=()=>{if(i>=list.length)return clearInterval(timer);$('player').textContent=list[i++]};step();timer=setInterval(step,900/$('speed').value)}
function translate(){play();const s=$('text').value.trim();if(s&&location.hash==='#chat')log(t('السامع','Hearing'),s)}
$('replay').onclick=play;
['السلام عليكم','أنا طبيب في المستشفى','شكراً يا صديقي','أمي وأبي في البيت','عندي صداع وحمى','أحمد 25'].forEach(s=>make(s,()=>{$('text').value=s;translate()},$('examples')));
const cats=[['الكل','All',''],['تحيات','Greetings','السلام عليكم,أهلاً وسهلاً,شكراً,تفضل'],['العائلة والناس','Family','أب,جد,أسرة,صديق,جار,ضيف'],['أفعال','Verbs','يأكل,يشرب,ينام'],['صفات ومشاعر','Feelings','سعيد,حزين'],['أماكن','Places','مدرسة,مستشفى'],['البيت','Home','باب,سرير'],['الصحة','Health','صداع,حمى,دواء'],['المهن','Jobs','طبيب,معلم'],['الدين','Religion','صلاة,صوم'],['الأرقام','Numbers','1,2,3'],['الحروف','Letters','أ,ب,ت']];
function dict(){$('cats').textContent='';cats.forEach((c,i)=>make(c[en?1:0],()=>{cat=i;dict()},$('cats')).className=i===cat?'on':'');
 const list=cats.filter((c,i)=>i&&(!cat||i===cat)).flatMap(c=>c[2].split(',')).filter(w=>w.includes($('search').value.trim()));
 $('grid').textContent='';list.forEach(w=>make('▶ '+w,e=>{e.target.textContent=t('الفيديو يُضاف من بياناتنا','Video comes from our data')},$('grid')));
 $('count').textContent=list.length+t(' إشارة تجريبية',' sample signs')}
$('search').oninput=dict;
function texts(){$('text').placeholder=t('اكتب جملة...','Type a sentence...');$('search').placeholder=t('ابحث عن كلمة...','Search for a word...');draw();dict()}
all('[data-en]').forEach(e=>e.dataset.ar=e.textContent);
$('lang').onclick=()=>{en=!en;all('[data-en]').forEach(e=>e.textContent=en?e.dataset.en:e.dataset.ar);document.documentElement.dir=en?'ltr':'rtl';document.documentElement.lang=en?'en':'ar';$('lang').textContent=en?'العربية':'English';texts()};
$('theme').onclick=()=>{const r=document.documentElement,d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=d?'light':'dark'};
addEventListener('hashchange',show);texts();show();
</script></body></html>
'''

# Added when a "signs" folder sits beside the app
DATA_JS = r'''<style>#player video{transform:none;object-fit:contain}</style><script>
const norm=s=>s.replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[^\p{L}\p{N}\s]/gu,' ').trim().replace(/\s+/g,' ');
const MAP=new Map(SIGNS.map(s=>[norm(s.w),s]));let chosen='',queue=[];
const url=s=>s.src.split('/').map(encodeURIComponent).join('/');
function show1(i){const s=queue[i],p=$('player');if(!s)return;p.textContent='';
 const img=/\.(png|jpe?g)$/i.test(s.src),m=document.createElement(img?'img':'video');m.src=url(s);m.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:contain';
 const next=()=>{if(p.contains(m))show1(i+1)};
 if(img)setTimeout(next,900/$('speed').value);else{m.muted=true;m.autoplay=true;m.onloadeddata=()=>m.playbackRate=+$('speed').value;m.onended=next;m.onerror=next}
 p.append(m)}
play=function(){const w=norm($('text').value).split(' ').filter(Boolean);queue=[];const missing=[];
 for(let i=0;i<w.length;){let n=Math.min(4,w.length-i),hit;for(;n;n--){const k=w.slice(i,i+n).join(' ');hit=MAP.get(k)||MAP.get(k.replace(/^(وال|ال|و)/,''));if(hit)break}
  if(hit){queue.push(hit);i+=n}else{for(const c of w[i])MAP.has(c)?queue.push(MAP.get(c)):missing.push(w[i]);i++}}
 $('micNote').textContent=missing.length?'لا توجد إشارة لـ: '+[...new Set(missing)].join('، '):'';$('player').textContent='';show1(0)};
dict=function(){$('cats').textContent='';['',...new Set(SIGNS.map(s=>s.c))].forEach(c=>make(c||t('الكل','All'),()=>{chosen=c;dict()},$('cats')).className=c===chosen?'on':'');
 const list=SIGNS.filter(s=>(!chosen||s.c===chosen)&&norm(s.w).includes(norm($('search').value)));$('grid').textContent='';
 list.forEach(s=>{const b=make(s.w,()=>{all('#grid button.on').forEach(x=>x.classList.remove('on'));b.classList.add('on');queue=[s];show1(0)},$('grid'))});$('count').textContent=list.length+t(' إشارة',' signs')};
$('replay').onclick=()=>show1(0);$('search').oninput=()=>dict();dict();
</script>'''

BASE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent


# Real camera recognition and microphone, handled in Python
LIVE_JS = r'''<script>
if(MOBILE){const call=name=>async data=>{const r=await fetch('api/'+name,{method:'POST',body:data instanceof Array?JSON.stringify(data):JSON.stringify([data])});if(!r.ok)throw new Error('HTTP '+r.status);return r.json()};
 window.pywebview={api:{predict:async f=>call('predict')(f),transcribe:call('transcribe')}}}
let rec=null;
const label=(e,a,b)=>{e.dataset.ar=a;e.dataset.en=b;e.textContent=t(a,b)};
const msg=(a,b)=>label($('note'),a,b);
const idle=()=>{clearInterval(rec&&rec.id);rec=null;label($('sim'),'ابدأ الإشارة','Start sign')};
idle();msg('شغّل الكاميرا، ثم اضغط «ابدأ الإشارة»','Turn on the camera, then press Start sign');
const oldStop=stop;stop=function(){idle();oldStop()};
$('camBtn').onclick=async()=>{if(stream)return stop();try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user'}});$('video').srcObject=stream}catch(e){msg('تعذر فتح الكاميرا','Could not open the camera')}};
$('sim').onclick=async()=>{const v=$('video');
 if(!stream)return msg('شغّل الكاميرا أولاً','Turn on the camera first');
 if(!rec){const c=document.createElement('canvas'),f=[];label($('sim'),'إنهاء الإشارة','End sign');
  rec={f,id:setInterval(()=>{if(!v.videoWidth||f.length>=300)return;c.width=640;c.height=640*v.videoHeight/v.videoWidth;c.getContext('2d').drawImage(v,0,0,c.width,c.height);f.push(c.toDataURL('image/jpeg',.8))},33)};return}
 const f=rec.f;idle();if(!f.length)return;$('sim').disabled=true;msg('جارٍ التعرف...','Recognizing...');
 try{const r=await pywebview.api.predict(f);
  if(r.error)msg('خطأ: '+r.error,'Error: '+r.error);
  else{const[w,p]=r.result[0];opts[words.length]=r.result.map(x=>x[0]);active=words.length;words.push(w);$('live').textContent=w;draw();sign(w);msg('الثقة: '+Math.round(p*100)+'%','Confidence: '+Math.round(p*100)+'%');if($('auto').checked)say(w)}}
 finally{$('sim').disabled=false}};
draw=function(){$('words').textContent=words.length?'':t('لم تُترجم أي إشارة بعد.','No sign translated yet.');
 opts.length=words.length;if(active>=words.length)active=words.length-1;
 words.forEach((w,i)=>{const b=make(w,()=>{active=i;draw()},$('words'));if(i===active)b.className='on'});
 const list=(active>=0&&opts[active])?opts[active]:[];$('altsBox').hidden=!list.length;$('alts').textContent='';
 list.forEach(opt=>{const b=make(opt,()=>{words[active]=opt;$('live').textContent=opt;draw();sign(opt)},$('alts'));if(opt===words[active])b.className='on'})};
draw();
</script>'''


# Avatar, WhatsApp-style voice recording
APP_JS = r'''<script>
const AV=$('avatar');
let avReady=false,pending='',tries=0,turn=0;
const avMsg=(a,b)=>{const e=$('avStatus');e.dataset.ar=a;e.dataset.en=b;e.textContent=t(a,b)};
const clean=s=>s.replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[^\p{L}\p{N}\s]/gu,' ').trim().replace(/\s+/g,' ');
const WORDS=new Map();for(const[id,x]of Object.entries(AV_MAP)){const k=clean(x.label);if(x.sigml&&!WORDS.has(k))WORDS.set(k,x)}
function match(text){const w=clean(text).split(' ').filter(Boolean),found=[],missing=[];
 for(let i=0;i<w.length;){let n=Math.min(5,w.length-i),hit;for(;n;n--){const k=w.slice(i,i+n).join(' ');hit=WORDS.get(k)||WORDS.get(k.replace(/^(وال|بال|ال|و)/,''))||WORDS.get('ال'+k);if(hit)break}
  if(hit){found.push(hit);i+=n;continue}
  const chars=[...w[i]].map(c=>WORDS.get(c));if(chars.every(Boolean))found.push(...chars);else missing.push(w[i]);i++}
 return{found,missing}}
function sign(text){pending=text;flush()}
async function flush(){if(!avReady||!pending)return;const{found,missing}=match(pending),mine=++turn;pending='';
 const miss=missing.length?' | لا توجد إشارة لـ: '+missing.join('، '):'';
 if(!found.length)return avMsg('لا توجد إشارة لهذا الكلام'+miss,'No sign for this text'+miss);
 try{const parts=await Promise.all(found.map(async x=>{const r=await fetch('avatar/'+x.sigml);if(!r.ok)throw new Error(x.sigml);return(await r.text()).replace(/<\?xml[^>]*\?>|<\/?sigml[^>]*>/g,'')}));
  if(mine!==turn)return;AV.contentWindow.CWASA.playSiGMLText('<sigml>'+parts.join('')+'</sigml>');
  const list=found.map(x=>x.label).join(' ← ');avMsg('يقلّد: '+list+miss,'Signing: '+list+miss)}
 catch(e){avMsg('تعذر تشغيل الإشارة: '+e.message,'Could not play the sign: '+e.message)}}
AV.onload=()=>{const id=setInterval(()=>{const w=AV.contentWindow;
  if(w.CWASA&&w.CWASA.ready){clearInterval(id);w.CWASA.ready.then(()=>{avReady=true;avMsg('الأفاتار جاهز','Avatar ready');flush()}).catch(e=>avMsg('تعذر تحميل الأفاتار: '+e,'Could not load the avatar: '+e))}
  else if(++tries>60){clearInterval(id);avMsg('تعذر تحميل الأفاتار','Could not load the avatar')}},500)};
if(AVATAR_OK)AV.src='avatar/embed.html';else{AV.hidden=true;avMsg('ملفات الأفاتار غير موجودة في: '+AVATAR_PATH,'Avatar files not found in: '+AVATAR_PATH)}
$('big').onclick=()=>{document.querySelector('main').classList.toggle('big');dispatchEvent(new Event('resize'))};
const side=()=>{const on=!['#dict','#about'].includes(location.hash);$('avatarBox').classList.toggle('off',!on);document.querySelector('main').classList.toggle('solo',!on);if(on)dispatchEvent(new Event('resize'))};
addEventListener('hashchange',side);side();
log=function(who,s){const p=document.createElement('div');p.className='msg';p.textContent=who+': '+s;
 const b=make('',()=>{sign(s);$('avatarBox').scrollIntoView({block:'nearest'})},p);b.dataset.ar='🤟 الأفاتار يقلّد';b.dataset.en='🤟 Sign with avatar';b.textContent=t(b.dataset.ar,b.dataset.en);
 $('log').append(p);$('log').scrollTop=$('log').scrollHeight;
 if(who===t('السامع','Hearing'))sign(s)};
function translate(){const s=$('text').value.trim();if(!s)return;log(t('السامع','Hearing'),s);$('text').value='';refresh()}
if(!HAS_VIDEOS)$('pbox').hidden=true;

let mic=null,busy=false;
const note=(a,b)=>{$('micNote').textContent=a?t(a,b):''};
const icons=send=>{$('icSend').toggleAttribute('hidden',!send);$('icMic').toggleAttribute('hidden',send);$('fab').setAttribute('aria-label',send?t('إرسال','Send'):t('تسجيل صوتي','Record voice'))};
const refresh=()=>icons(!!mic||!!$('text').value.trim());
$('text').oninput=refresh;
$('text').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();translate()}};
async function startRec(){busy=true;note();
 try{const stream=await navigator.mediaDevices.getUserMedia({audio:true}),ctx=new AudioContext(),woke=ctx.resume(),src=ctx.createMediaStreamSource(stream),node=ctx.createScriptProcessor(4096,1,1),parts=[];
  node.onaudioprocess=e=>{const d=e.inputBuffer.getChannelData(0);parts.push(new Float32Array(d));
   const level=Math.sqrt(d.reduce((a,v)=>a+v*v,0)/d.length),bar=document.createElement('b');bar.style.height=Math.min(30,3+level*220)+'px';$('wave').append(bar);if($('wave').childElementCount>80)$('wave').firstChild.remove();
   const sec=Math.floor(parts.length*4096/ctx.sampleRate);$('time').textContent=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0');if(sec>=60)stopRec(true)};
  src.connect(node);node.connect(ctx.destination);mic={stream,ctx,node,parts};
  $('wave').textContent='';$('time').textContent='0:00';$('text').hidden=true;$('recbar').hidden=false}
 catch(e){note('تعذر فتح الميكروفون: '+e.message,'Could not open the microphone: '+e.message)}
 busy=false;refresh()}
function wav(parts,rate){const all_=new Float32Array(parts.reduce((a,p)=>a+p.length,0));let o=0;parts.forEach(p=>{all_.set(p,o);o+=p.length});
 const step=rate/16000,len=Math.floor(all_.length/step),v=new DataView(new ArrayBuffer(44+len*2)),str=(p,x)=>[...x].forEach((c,i)=>v.setUint8(p+i,c.charCodeAt(0)));
 str(0,'RIFF');v.setUint32(4,36+len*2,true);str(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);str(36,'data');v.setUint32(40,len*2,true);
 for(let i=0;i<len;i++){const a=Math.floor(i*step),b=Math.max(a+1,Math.floor((i+1)*step));let sum=0;for(let j=a;j<b;j++)sum+=all_[j];v.setInt16(44+i*2,Math.max(-1,Math.min(1,sum/(b-a)))*32767,true)}
 return new Blob([v],{type:'audio/wav'})}
function stopRec(send){if(!mic)return;const m=mic;mic=null;m.node.onaudioprocess=null;m.node.disconnect();m.stream.getTracks().forEach(x=>x.stop());
 $('recbar').hidden=true;$('text').hidden=false;refresh();const rate=m.ctx.sampleRate;m.ctx.close();
 if(!send||!m.parts.length)return;const blob=wav(m.parts,rate),r=new FileReader();
 busy=true;$('fab').disabled=true;note('جارٍ تحويل الصوت إلى نص...','Turning speech into text...');
 r.onload=async()=>{try{const res=await pywebview.api.transcribe(r.result);
   if(res.error)note('خطأ: '+res.error,'Error: '+res.error);else if(!res.text)note('لم يتم التعرف على كلام واضح.','No clear speech was heard.');else{note();$('text').value=res.text;translate()}}
  catch(e){note('خطأ: '+e,'Error: '+e)}finally{busy=false;$('fab').disabled=false;refresh()}};
 r.readAsDataURL(blob)}
$('fab').onclick=()=>{if(busy)return;if(mic)stopRec(true);else if($('text').value.trim())translate();else startRec()};
$('trash').onclick=()=>stopRec(false);
addEventListener('keydown',e=>{if(e.key==='Escape')stopRec(false)});
addEventListener('hashchange',()=>stopRec(false));
all('#examples button').forEach(b=>b.addEventListener('click',refresh));
</script>'''


class Api:
    def __init__(self):
        self._whisper = None
        self._lock = threading.Lock()
        sys.path.insert(0, str(BASE))
        try:
            self._model, self._error = importlib.import_module("my_model"), ""
        except Exception as e:
            self._model, self._error = None, str(e)

    def predict(self, images):
        if not self._model:
            return {"error": "النموذج غير متصل: " + self._error}
        try:
            import cv2
            import numpy as np
            frames = [cv2.imdecode(np.frombuffer(base64.b64decode(i.split(",")[1]), np.uint8), cv2.IMREAD_COLOR)
                      for i in images]
            result = [[str(w), float(p)] for w, p in self._model.predict(frames)[:5]]
            return {"result": result} if result else {"error": "لا نتيجة"}
        except Exception as e:
            return {"error": str(e)}

    def _speech_model(self):
        with self._lock:
            if self._whisper is None:
                from faster_whisper import WhisperModel     # first use downloads the model (internet)
                self._whisper = WhisperModel("small", device="cpu", compute_type="int8")
        return self._whisper

    def transcribe(self, data_url):
        try:
            import numpy as np
            with wave.open(io.BytesIO(base64.b64decode(data_url.split(",")[1]))) as w:
                audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            segments, _ = self._speech_model().transcribe(audio, language="ar", vad_filter=True)
            return {"text": " ".join(x.text.strip() for x in segments).strip()}
        except Exception as e:
            return {"error": str(e)}


def load_signs():
    signs, labels, videos = [], BASE / "karsl502_labels.csv", BASE / "KArSL_one_signer"
    if labels.exists() and videos.is_dir():
        with open(labels, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                p = videos / f"{int(r['SignID']):04d}.mp4"
                if p.exists():
                    signs.append({"w": r["Sign-Arabic"].strip(), "src": "media/" + p.relative_to(BASE).as_posix(), "c": "عام"})
    root = BASE / "signs"
    for p in sorted(root.rglob("*")):
        if p.suffix.lower() in {".mp4", ".webm", ".jpg", ".jpeg", ".png"}:
            signs.append({"w": p.stem.replace("_", " "), "src": "media/" + p.relative_to(BASE).as_posix(),
                          "c": p.parent.name if p.parent != root else "عام"})
    return signs


# The full avatar (all 502 signs) is the "site" folder
AVATAR = BASE / "KArSL_avatar" / "KArSL_avatar" / "site"
if not AVATAR.is_dir():
    AVATAR = BASE / "KArSL_avatar" / "site"


def build_page(mobile=False):
    signs = load_signs()
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("<", "\\u003c")
    needed = ["embed.html", "label_map.json", "cwa/allcsa.js", "cwa/cwacfg.json", "avatars/marc.jar"]
    lost = [n for n in needed if not (AVATAR / n).is_file()]
    words = {} if lost else json.loads((AVATAR / "label_map.json").read_text(encoding="utf-8-sig"))
    if not (BASE / "xslt-polyfill.min.js").is_file():
        lost.append("xslt-polyfill.min.js (put it beside signbridge.py)")
    where = f"{AVATAR}  ({', '.join(lost)})" if lost else str(AVATAR)
    scripts = (f"<script>const AVATAR_OK={js(not lost)},AV_MAP={js(words)},"
               f"AVATAR_PATH={js(where)},HAS_VIDEOS={js(bool(signs))},MOBILE={js(mobile)};</script>")
    if signs:
        scripts += "<script>const SIGNS=" + js(signs) + ";</script>" + DATA_JS
    return HTML.replace("</body>", scripts + LIVE_JS + APP_JS + "</body>").encode("utf-8")


class Handler(SimpleHTTPRequestHandler):
    """Serves the app page, the sign videos and the avatar simulator from one local address."""
    page = b""
    code = ""      # access code, only used for the phone version
    api = None
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".json": "application/json", ".xsl": "text/xml"}

    def log_message(self, *args):
        pass

    def send_bytes(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        return not self.code or f"sb={self.code}" in self.headers.get("Cookie", "").replace(" ", "").split(";")

    def do_HEAD(self):
        if not self.allowed():
            return self.send_error(403)
        super().do_HEAD()

    def do_POST(self):
        if not (self.code and self.allowed()):
            return self.send_error(403)
        size = int(self.headers.get("Content-Length") or 0)
        name = urlsplit(self.path).path
        if name not in ("/api/predict", "/api/transcribe") or not 0 < size <= 60_000_000:
            return self.send_error(400)
        data = json.loads(self.rfile.read(size))
        with API_LOCK:
            result = self.api.predict(data) if name == "/api/predict" else self.api.transcribe(data[0])
        self.send_bytes(json.dumps(result, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def send_video(self, file):
        size = file.stat().st_size
        first, last = self.headers["Range"].split("=")[1].split(",")[0].split("-")
        start = int(first) if first else max(0, size - int(last))
        end = min(int(last), size - 1) if first and last else size - 1
        if start > end:
            return self.send_error(416)
        self.send_response(206)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with open(file, "rb") as f:
            f.seek(start)
            self.wfile.write(f.read(end - start + 1))

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        if self.code and urlsplit(self.path).query == "k=" + self.code:
            self.send_response(302)
            self.send_header("Set-Cookie", f"sb={self.code}; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=2592000")
            self.send_header("Location", "/#chat")
            self.end_headers()
            return
        if not self.allowed():
            return self.send_error(403, "Open the full address shown on the computer")
        if path.startswith("/media/") and path.endswith(".mp4") and self.headers.get("Range"):
            file = Path(self.translate_path(self.path))
            if file.is_file():
                return self.send_video(file)
        if path == "/":
            return self.send_bytes(self.page, "text/html; charset=utf-8")
        if path in ("/avatar/cwaclientcfg.json", "/avatar/cwa/cwacfg.json"):
            file = AVATAR / path[len("/avatar/"):]
            if file.is_file():
                config = json.loads(file.read_text(encoding="utf-8-sig"))
                config["jasBase"] = f"{'https' if self.code else 'http'}://{self.headers['Host']}/avatar/"
                if "cwaBase" in config:
                    config["cwaBase"] = config["jasBase"] + "cwa/"
                return self.send_bytes(json.dumps(config).encode("utf-8"), "application/json; charset=utf-8")
        # New Chrome/Edge versions removed XSLT, which the avatar player needs: add a replacement
        if path == "/avatar/xslt-polyfill.js":
            return self.send_bytes((BASE / "xslt-polyfill.min.js").read_bytes(), "text/javascript; charset=utf-8")
        if path == "/avatar/embed.html" and (AVATAR / "embed.html").is_file():
            html = (AVATAR / "embed.html").read_text(encoding="utf-8-sig")
            html = html.replace("<head>", '<head><script src="xslt-polyfill.js" charset="utf-8"></script>', 1)
            return self.send_bytes(html.encode("utf-8"), "text/html; charset=utf-8")
        super().do_GET()

    def translate_path(self, path):
        url = unquote(urlsplit(path).path)
        parts = [p for p in url.split("/") if p]
        if any(p in (".", "..") or "\\" in p or ":" in p for p in parts):
            return str(AVATAR / "not-found")
        if parts[:1] == ["media"] and parts[1:2] in (["KArSL_one_signer"], ["signs"]):
            return str(BASE.joinpath(*parts[1:]))
        if parts[:1] != ["avatar"]:
            return str(AVATAR / "not-found")
        parts = parts[1:]
        if parts == ["cwa", "h2s.xsl"]:
            return str(AVATAR / "h2s.xsl")
        if parts[:2] == ["cwa", "shaders"]:
            parts = parts[1:]
        return str(AVATAR.joinpath(*parts))


API_LOCK = threading.Lock()


def start_server():
    Handler.page = build_page()
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/"


def local_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))      # sends nothing, only picks the network card
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def certificate(ip):
    """A self-signed certificate: phones only allow the camera and microphone over HTTPS."""
    cert_file, key_file = BASE / f"mobile_{ip}.crt", BASE / f"mobile_{ip}.key"
    if not (cert_file.is_file() and key_file.is_file()):
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.x509.oid import NameOID
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "SignBridge")])
        now = datetime.datetime.now(datetime.timezone.utc)
        cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
                .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
                .not_valid_after(now + datetime.timedelta(days=365))
                .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address(ip))]), False)
                .sign(key, hashes.SHA256()))
        key_file.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                               serialization.NoEncryption()))
        cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return cert_file, key_file


def serve_mobile(api, port=8443):
    ip = local_ip()
    code_file = BASE / "mobile_code.txt"
    if not code_file.is_file():
        code_file.write_text(secrets.token_hex(3))
    Handler.code, Handler.api = code_file.read_text().strip(), api
    Handler.page = build_page(mobile=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(*certificate(ip))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    server.handle_error = lambda *args: None     # phones drop connections while accepting the certificate
    print(f"\nOn the phone (same Wi-Fi) open:\n\n    https://{ip}:{port}/?k={Handler.code}\n\nPress Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    api = Api()                      # loads my_model before the window opens
    if "--mobile" in sys.argv:
        if hasattr(api._model, "start_warmup"):
            api._model.start_warmup()
        threading.Thread(target=api._speech_model, daemon=True).start()
        serve_mobile(api)
        sys.exit()
    import webview
    webview.create_window("SignBridge AI", start_server(), width=1400, height=880, js_api=api)
    if hasattr(api._model, "start_warmup"):
        api._model.start_warmup()
    threading.Thread(target=api._speech_model, daemon=True).start()
    webview.start()
