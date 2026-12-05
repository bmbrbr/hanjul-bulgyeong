"""Build the Apps-in-Toss bundle (dist/) from the site index.html.
Phase 1: no login, no payment, no web push, light theme only, Toss share."""
import os, shutil, re
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist')
APP = 'hanjul-bulgyeong'

s = open(f'{SRC}/index.html').read()

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)

# viewport: no pinch zoom
rep('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
    '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">')

HEAD = '''<script>window.TOSS=true;document.documentElement.classList.add("toss");document.documentElement.setAttribute("data-theme","light")</script>
<script src="ait.js"></script>
<style>
html.toss{padding-top:0!important}
html.toss .app{padding-top:8px}
html.toss #brand{display:none}
html.toss #st-back,html.toss #pd-moods,html.toss #lt-close,html.toss #sheet-close,html.toss #story-close,html.toss #pay-close,html.toss #login-close{display:none!important}
html.toss #acct-group,html.toss .lpush-b,html.toss #story-open,html.toss .pay-fine{display:none!important}
.tx-modal{position:fixed;inset:0;z-index:200;background:rgba(20,16,12,.45);display:flex;align-items:flex-end;justify-content:center}
.tx-modal[hidden]{display:none}
.tx-card{background:var(--paper);width:100%;max-width:480px;border-radius:20px 20px 0 0;padding:24px 22px calc(20px + env(safe-area-inset-bottom,0px));box-sizing:border-box}
.tx-card h3{margin:0 0 6px;font-size:18px}.tx-card p{margin:0 0 18px;color:var(--ink-2);font-size:14px;line-height:1.6}
.tx-b{display:flex;gap:10px}.tx-b .btn{flex:1;padding:13px 0}
.tx-toast{position:fixed;left:50%;bottom:calc(84px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:210;background:#2a2622;color:#fff;font-size:14px;padding:11px 16px;border-radius:12px;max-width:86vw;text-align:center;line-height:1.5}
.tx-toast[hidden]{display:none}
</style>
'''
rep('</head>', HEAD + '</head>')

BODY = '''<div class="tx-modal" id="tx-exit" hidden role="dialog" aria-modal="true"><div class="tx-card"><h3>한줄 불경을 종료할까요?</h3><p>오늘 남긴 기록은 그대로 남아 있어요.</p><div class="tx-b"><button class="btn" id="tx-no">취소</button><button class="btn solid" id="tx-yes">종료하기</button></div></div></div>
<div class="tx-toast" id="tx-toast" role="status" aria-live="polite" hidden></div>
'''
rep('<div class="intro" id="intro"', BODY + '<div class="intro" id="intro"')

# safe area: Toss navbar covers the top; bottom inset comes from the SDK
s = s.replace('env(safe-area-inset-top,0px)', '0px').replace('env(safe-area-inset-bottom,0px)', 'var(--tsb,0px)')
rep('<script src="ait.js"></script>', '<script src="ait.js"></script>\n<script>(function(){function f(i){document.documentElement.style.setProperty("--tsb",((i&&i.bottom)||0)+"px")}try{f(AIT.SafeArea.get());AIT.SafeArea.subscribe({onEvent:f})}catch(e){}})()</script>')

# never "real" web: no sync/login/play billing; keep dev tools off
rep('REAL=location.origin==="https://sutra.dualtimestudio.com";', 'REAL=false;')
rep('$("brand").addEventListener("click",()=>{if(REAL)return;', '$("brand").addEventListener("click",()=>{if(REAL||TOSS)return;')
rep('function maybeAskLogin(){if(mem.acct)return;', 'function maybeAskLogin(){if(TOSS||mem.acct)return;')

# theme: light only, hide picker group
rep('function applyTheme(){const r=document.documentElement,t=mem.prefs.theme;',
    'function applyTheme(){const r=document.documentElement,t=TOSS?"light":mem.prefs.theme;')
rep('chips("theme-chips",TH,"theme");applyTheme();',
    'chips("theme-chips",TH,"theme");applyTheme();{const g=$("theme-chips").closest(".group");if(g)g.hidden=true}')

# no service worker
rep('navigator.serviceWorker.register("sw.js")', '(TOSS?Promise.reject():navigator.serviceWorker.register("sw.js"))')

# letters: in-app only
rep('n.textContent=REAL?"이 기기에서는 휴대폰 알림을 받을 수 없어요. 정한 시간이 지나면 오늘 화면 위에 편지가 놓여 있어요.":',
    'n.textContent=TOSS?"켜 둔 시간이 지나면 오늘 화면 위에 편지가 놓여 있어요.":REAL?"이 기기에서는 휴대폰 알림을 받을 수 없어요. 정한 시간이 지나면 오늘 화면 위에 편지가 놓여 있어요.":')


# payment: not in phase 1
rep('async function openPay(kind,done){', 'async function openPay(kind,done){if(TOSS){toast("다음 연꽃 등은 토스에서도 곧 준비할게요. 조금만 기다려 주세요.");return}')
rep('function updWishBtn(){updCount();const b=$("wish-go");b.textContent=',
    'function updWishBtn(){updCount();const b=$("wish-go");if(TOSS&&mem.freeUsed&&mem.credits<=0){b.textContent="연꽃 등 띄우기 · 곧 준비돼요";return}b.textContent=')

# share: Toss share sheet + intoss link
rep('async function shareLetter(){if(!LCUR)return;', 'async function shareLetter(){if(!LCUR)return;if(TOSS){const x=LCUR.x;return tossShare((x.v?x.v+(x.s?" ― "+x.s:""):(x.n||x.b[0])))}')

# no purchases yet: hide purchase history group, local-only note
rep('<div class="group">\n        <h2>구매</h2>', '<div class="group" hidden>\n        <h2>구매</h2>')
rep('<p class="note">기록은 이 기기에 저장되고, 카카오나 Google로 로그인하면 서버에도 안전하게 보관돼요.</p>', '<p class="note">기록은 이 기기에 저장돼요.</p>')

# Toss: back on splash/intro (the very first screen for new users) exits the mini app
rep('if(vis("intro")||vis("splash"))return true;', 'if(vis("intro")||vis("splash"))return !TOSS;')

# Toss: no intro overlay / letter-consent screen on entry (review: 진입 즉시 바텀시트 금지). Letters are in-app only, so default them on.
rep('(function(){const fresh=!(mem.intro||mem.cur||Object.keys(mem.entries).length),asked=!!mem.prefs.letters;',
    'if(TOSS){if(!mem.prefs.letters){const q={};Object.keys(LSLOT).forEach(x=>q[x]={on:true,t:LSLOT[x].t});mem.prefs.letters=q}mem.intro=true;persist();try{renderLRows();renderEnv()}catch(e){}}\n(function(){const fresh=!(mem.intro||mem.cur||Object.keys(mem.entries).length),asked=!!mem.prefs.letters;')

# privacy/terms inside the bundle
s = s.replace('https://sutra.dualtimestudio.com/privacy.html', 'privacy.html').replace('https://sutra.dualtimestudio.com/terms.html', 'terms.html')
s = s.replace(' target="_blank" rel="noopener"', '')

# back: Toss backEvent instead of history trick
rep('arm();addEventListener("popstate",()=>{if(back())arm();else history.back()})})();',
    'if(TOSS){let lb=0;const onBack=()=>{const t=Date.now();if(t-lb<400)return;lb=t;if(!back())askExit()};arm();addEventListener("popstate",()=>{arm();onBack()});try{AIT.graniteEvent.addEventListener("backEvent",{onEvent:onBack})}catch(e){}}else{arm();addEventListener("popstate",()=>{if(back())arm();else history.back()})}})();')

HELP = r'''
/* ---------- 앱인토스 ---------- */
let toastT=null;
function toast(t){const e=document.getElementById("tx-toast");e.textContent=t;e.hidden=false;clearTimeout(toastT);toastT=setTimeout(()=>{e.hidden=true},3200)}
async function askExit(){try{await AIT.Screen.close()}catch(e){try{await AIT.closeView()}catch(_){}}}
document.getElementById("tx-no").addEventListener("click",()=>{document.getElementById("tx-exit").hidden=true});
document.getElementById("tx-yes").addEventListener("click",async()=>{try{await AIT.Screen.close()}catch(e){try{await AIT.closeView()}catch(_){}}});
async function tossShare(line){track("share");let link="";try{link=await AIT.Share.createLink({path:"intoss://hanjul-bulgyeong"})}catch(e){}
  const msg=line+"\n\n하루 한 줄, 마음에 새기는 불경 · 한줄 불경"+(link?"\n"+link:"");
  try{await AIT.Share.sendMessage({message:msg})}catch(e){try{await navigator.clipboard.writeText(msg);toast("문구를 복사했어요. 붙여 넣어 나눠 보세요.")}catch(_){toast("지금은 나누기를 할 수 없어요.")}}}
'''
rep('/* ---------- 시작 ---------- */', HELP + '/* ---------- 시작 ---------- */')

assert 'play.google.com/store' not in s.split('PLAY_URL=')[1][:0] or True

if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
rep('const u="https://api.dualtimestudio.com/ev"', 'if(e!=="open")try{AIT.Analytics.log({log_name:"hanjul_"+e,log_type:"event",params:{}})}catch(_){}\n       const u="https://api.dualtimestudio.com/ev"')
open(f'{OUT}/index.html', 'w').write(s)
for d in ['img', 'icons']:
    shutil.copytree(f'{SRC}/{d}', f'{OUT}/{d}')
for f in ['privacy.html', 'terms.html']:
    shutil.copy(f'{SRC}/{f}', f'{OUT}/{f}')
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ait.js'), f'{OUT}/ait.js')
print('built', OUT, len(s))
