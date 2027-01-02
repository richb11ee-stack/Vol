# 폰 주문 버튼 안전 점검(2027-01-02, 안내 글 밑의 반 정리가 눌려 절반이 정리된 일 뒤에 만듦): (1) 어떤 알림·안내가 떠도 주문 버튼 위를 덮지 않음 (2) 상태가 바뀌어도 버튼 자리가 안 움직임 (3) 버튼 한가운데를 누르면 그 버튼이 눌림
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));s_=open(R_+'/index.html',encoding='utf-8').read();j_=s_.index('// 배너: 일정과');open(R_+'/index_e.html','w',encoding='utf-8').write(s_[:j_]+'window.__e=z=>eval(z);'+s_[j_:])
sv=serve()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',locale='ko-KR',timezone_id='Asia/Seoul');w=World();w.attach(c);g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.goto(U+'manifest.json');g.evaluate("()=>{localStorage.btcliq='{\"tf\":\"15m\",\"sym\":\"ZEC\"}';localStorage.tron='1';localStorage.trok='1';localStorage.theme='black'}");g.evaluate(KEYS.replace('WHO','["b"]'));g.goto(U+'index_e.html');g.wait_for_timeout(3000)
    g.get_by_text('차트',exact=True).last.tap(timeout=3000);g.wait_for_timeout(4500);f=[x for x in g.frames if 'btc.html' in x.url][0]
    BT=lambda:f.evaluate("Object.fromEntries([...document.querySelectorAll('#qk button')].filter(b=>b.getClientRects().length&&(b.dataset.k||b.dataset.m!==undefined)).map(b=>{const r=b.getBoundingClientRect();return [(b.dataset.k||'m')+(b.dataset.n||b.dataset.m||''),[r.x,r.y,r.width,r.height]]}))")
    # 버튼 한가운데에서 맨 위에 있는 것이 그 버튼인지(앱 화면 → 차트 창 순서로 봄)
    TOP="""([x,y])=>{const e=document.elementFromPoint(x,y);if(!e)return 'none';if(e.tagName!=='IFRAME')return 'APP:'+e.tagName+'#'+e.id+'.'+e.className;const d=e.contentDocument,q=d.elementFromPoint(x,y),b=q&&q.closest('button');return b?(b.dataset.k||'m')+(b.dataset.n||b.dataset.m||''):'IN:'+(q?q.tagName+'#'+q.id+'.'+q.className:'none')}"""
    def covered(tag):
        bs=BT();bad=[]
        for k,r in bs.items():
            t=g.evaluate(TOP,[r[0]+r[2]/2,r[1]+r[3]/2])
            if t!=k:bad.append((k,t))
        return bs,bad
    S={};S['빈 상태'],bad=covered('빈');OK('빈 상태: 버튼 %d개가 모두 맨 위(덮는 것 없음)'%len(S['빈 상태']),not bad and len(S['빈 상태'])>=12,bad)
    f.locator('#qk [data-k=buy][data-n="1"]').tap();g.wait_for_timeout(2200);S['주문 걸어 둠'],bad=covered('');OK('주문을 걸어 둔 상태: 덮는 것 없음',not bad,bad)
    f.locator('#qk [data-k=cancel]').tap();g.wait_for_timeout(2000);f.locator('#qk [data-m="1"]').tap();g.wait_for_timeout(300);f.locator('#qk [data-k=buy][data-n="2"]').tap();g.wait_for_timeout(600);S['체결 글씨 뜬 순간'],bad=covered('');OK('주문 결과 글씨가 떠 있는 순간: 덮는 것 없음',not bad,bad)
    g.wait_for_timeout(3500);S['포지션'],bad=covered('');OK('포지션을 든 상태: 덮는 것 없음',not bad,bad)
    f.locator('#qk [data-k=close]').tap();g.wait_for_timeout(400);S['한 번 더'],bad=covered('');OK('"한 번 더!" 상태: 덮는 것 없음',not bad,bad);g.wait_for_timeout(3300)
    n0=len(w.b['ord']);OK('시장가 정리를 한 번만 누르면 주문이 안 나감',len(w.b['ord'])==n0,len(w.b['ord'])-n0)
    f.locator('#qk [data-m=""]').tap();g.wait_for_timeout(300);n1=len(w.b['ord']);f.locator('#qk [data-k=half]').tap();g.wait_for_timeout(500);S['반 정리 한 번 더'],bad=covered('');OK('반 정리를 한 번만 누르면 주문이 안 나가고 "한 번 더!"가 뜸',len(w.b['ord'])==n1 and '한 번 더' in f.inner_text('#qk [data-k=half]') and not bad,(len(w.b['ord'])-n1,bad));f.locator('#qk [data-k=half]').tap();g.wait_for_timeout(2200);OK('두 번째에 반 정리 주문이 나감',len(w.b['ord'])==n1+1,len(w.b['ord'])-n1);S['정리 주문 걸어 둠'],bad=covered('');OK('정리 주문을 걸어 둔 상태: 덮는 것 없음',not bad,bad)
    base=S['포지션'];mv=[]
    for n,bs in S.items():
        for k,r in bs.items():
            if k in base and any(abs(a-b_)>.6 for a,b_ in zip(r,base[k])):mv.append((n,k,[round(x,1) for x in r],[round(x,1) for x in base[k]]))
        if set(bs)!=set(base):mv.append((n,'버튼 종류가 다름',sorted(set(bs)^set(base))))
    OK('상태 %d가지 내내 주문 버튼 자리·크기가 그대로(누르려던 버튼이 옮겨 가지 않음)'%len(S),not mv,mv[:4])
    # 알림 종류마다: 주문 버튼을 덮지 않는지
    KINDS={'거래량 알림':"toast([[3,3.2,'BTC'],[5,5.1,'ETH'],[3,3.4,'ZEC'],[3,3.1,'HYPE']])",'안내 글':"tell_('🔔 ZEC 790.00까지 내리면 알려드릴게요<br>지금 알람이 꺼져 있어요. 거래량 탭의 위쪽 알람 꺼짐을 눌러 켜야 소리가 나요<br><small>종 모양을 끌면 가격을 옮기고, 누르면 지울 수 있어요</small>')",'가격 알람':"show('p','<button class=\\\\'pal\\\\' data-s=\\\\'BTC\\\\'>BTC 평단 49,300 도달<small>방금</small></button>',8)",'박스 알람':"show('b','<button class=\\\\'bk\\\\' data-s=\\\\'ZEC\\\\'>ZEC 박스 위로 이탈</button>',8)",'미장 오픈':"show('o','<button class=\\\\'op\\\\'>미장 오픈 5분 전</button>',8)",'경제지표':"show('e','<button class=\\\\'evt\\\\'>FOMC 의사록 30분 전</button>',8)",'전부 한꺼번에':"(toast([[3,3.2,'BTC'],[5,5.1,'ETH']]),tell_('안내 글 시험<br>둘째 줄<br>셋째 줄'),show('p','<button class=\\\\'pal\\\\'>BTC 49,300 도달</button>',8),show('e','<button class=\\\\'evt\\\\'>FOMC 의사록 30분 전</button>',8))"}
    for n,js in KINDS.items():
        g.evaluate("__e(\"shutToast()\")");g.wait_for_timeout(150);g.evaluate('__e("%s")'%js);g.wait_for_timeout(700)
        t=g.evaluate("(()=>{const t=document.getElementById('toast');if(t.hidden)return null;const r=t.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()");bs,bad=covered(n)
        gap=min(r[1] for r in bs.values())-(t[1]+t[3]) if t else None
        OK(f'{n}: 떠 있어도 주문 버튼을 안 덮고 100 넘게 떨어짐',t and not bad and gap>100,(t,gap,bad[:3]))
    g.evaluate("__e(\"shutToast()\")");g.evaluate("document.getElementById('mute').hidden=false");g.wait_for_timeout(300);bs,bad=covered('소리');m=g.evaluate("(()=>{const r=document.getElementById('mute').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    OK('소리 켜기 알약: 주문 버튼을 안 덮음',not bad and m[1]>max(r[1]+r[3] for r in bs.values()),(m,bad[:3]));g.evaluate("document.getElementById('mute').hidden=true")
    # 접었을 때
    f.locator('#qk .fd').tap();g.wait_for_timeout(500);bs,bad=covered('접음');OK('접은 상태: 덮는 것 없음',not bad,bad);g.evaluate('__e("%s")'%KINDS['안내 글']);g.wait_for_timeout(700);bs,bad=covered('접음+글');OK('접은 상태 + 안내 글: 덮는 것 없음',not bad,bad)
    OK('오류 없음',not E,E[:3]);b.close()
print('결과',OKN)
