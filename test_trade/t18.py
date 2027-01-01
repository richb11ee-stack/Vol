# 차트의 + 단추로 지정가 주문: 지금 가격보다 아래는 롱, 위는 숏. 걸기를 눌러야만 나가고, 취소·알람은 주문을 안 보냄
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
sv=serve();I='ZEC-USDT-SWAP'
def one(pw,ex):
    w=World();w.lim=1;okx=ex=='o';X=w.o if okx else w.b;tag='OKX' if okx else '바이낸스'
    b,c,g,E=go(pw,w,who=(ex,),ls=dict(trex=ex)) if okx else go(pw,w,who=(ex,))
    R=lambda:g.inner_text('#qk .a').replace('\n',' ');SAY=lambda:g.inner_text('#qk .t')
    f=[fr for fr in g.frames if 'btc.html' in fr.url];f=f[0] if f else g
    live=lambda:[o for o in X['ord'].values() if o.get('state',o.get('status')) in('live','NEW')]
    sentn=lambda:len([1 for m,a in X['calls'] if m in('order','order.place')])
    card=lambda:f.evaluate("(()=>{const c=document.querySelector('#qo .c');return c.hidden?'':c.querySelector('p').textContent+' | '+c.querySelector('small').textContent+' | '+[...c.querySelectorAll('button')].filter(b=>!b.hidden).map(b=>b.textContent).join(',')})()")
    ask=lambda p:f.evaluate("p=>{window.__bell=0;return TR.ask(p,()=>{window.__bell++})}",p)
    btn=lambda y,wt=1500:(f.locator(f'#qo .c [data-y="{y}"]').tap(timeout=4000),g.wait_for_timeout(wt))
    px=w.px;lo=round(px*.99,2);hi=round(px*1.01,2);n0=sentn()
    OK(tag+' 아래 가격: 묻는 칸이 뜸(지정가 롱 1개)',ask(lo) is True and '지정가 롱 1개' in card() and '취소,알람,걸기' in card(),card())
    OK(tag+' 묻는 칸이 떴을 뿐 주문은 안 나감',sentn()==n0 and not live(),X['calls'][-3:])
    btn('0',600);OK(tag+' 취소: 칸이 닫히고 주문 없음',card()=='' and sentn()==n0,card())
    ask(lo);btn('a',600);OK(tag+' 알람: 알람만 걸리고 주문 없음',f.evaluate("window.__bell")==1 and sentn()==n0 and card()=='',(card(),sentn()))
    ask(lo);btn('1');o=live();OK(tag+' 걸기: 주문이 정확히 하나 나감',sentn()==n0+1 and len(o)==1,(sentn()-n0,o,SAY()))
    if o:
        q=o[0];pr=float(q.get('px') or q.get('price'));sd=q['side'].lower()
        OK(tag+' 고른 가격에 사는 주문(메이커 전용)',sd=='buy' and abs(pr-lo)<w.tick*.51 and (q.get('ordType')=='post_only' if okx else q['type']=='LIMIT'),q)
    OK(tag+' 걸었다고 알려 주고 걸어 둔 주문으로 보임','지정가 롱 1개' in SAY() and '걸었어요' in SAY() and '주문 걸어 둠' in R(),(SAY(),R()))
    # 가격이 내려와 닿으면 체결
    w.feed(lo-w.tick*2);g.wait_for_timeout(2600);OK(tag+' 가격이 닿으면 체결되어 롱이 생김','롱' in R() and not live(),R())
    # 위 가격: 롱을 들고 있으니 1번 파는 단추의 뜻(롱정리)대로
    w.feed(px);g.wait_for_timeout(2200);n1=sentn();ask(hi);t=card();OK(tag+' 위 가격: 파는 쪽 칸이 뜸',('지정가' in t and '1개' in t),t)
    btn('1');o=live();OK(tag+' 위 가격 걸기: 파는 주문 하나',sentn()==n1+1 and len(o)==1 and o[0]['side'].lower()=='sell' and abs(float(o[0].get('px') or o[0].get('price'))-hi)<w.tick*.51,(o,SAY()))
    # 주문 취소 단추로 지워짐
    g.locator('#qk [data-k=cancel]').tap(timeout=4000);g.wait_for_timeout(1500);OK(tag+' 주문 취소로 지워짐',not live(),(live(),SAY()))
    # 칸이 뜬 뒤 가격이 그 자리를 지나가면: 걸기를 눌러도 안 보냄
    n2=sentn();lo2=round(w.px*.995,2);ask(lo2);w.feed(lo2-w.tick*5);g.wait_for_timeout(1500);btn('1');OK(tag+' 가격이 이미 지나갔으면 주문을 안 보냄',sentn()==n2 and not live() and '아래에만' in SAY(),(sentn()-n2,SAY()))
    OK(tag+' 지금 가격과 같은 자리는 칸을 안 띄움(알람으로 넘어감)',f.evaluate("TR.ask(%r,()=>{})"%w.px) is False)
    OK(tag+' 오류 없음',not E,E[:3]);b.close()
with sync_playwright() as pw:
    one(pw,'b');one(pw,'o')
print('결과',OKN)
