# 양방향(헤지) 계정: 한쪽만 들고 있을 때 반대쪽으로 바꿔 보고 새로 들어가기
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
exec(open(os.path.join(HERE,'t6.py'),encoding='utf-8').read().split('\nsv=serve()')[0].split('from h import *')[1])   # HW: 양방향 가짜 바이낸스
sv=serve();SHOT=sys.argv[1] if len(sys.argv)>1 else ''
def kit(g,B):
    R=lambda:g.inner_text('#qk .a').replace('\n',' ');SAY=lambda:g.inner_text('#qk .t')
    Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    def T(k,n=None,wt=1100):Bn(k,n).click(timeout=4000);g.wait_for_timeout(wt)
    L=lambda k,n=1:Bn(k,n).inner_text().replace('\n',' ');last=lambda:list(B['ord'].values())[-1]
    return R,SAY,Bn,T,L,last
with sync_playwright() as pw:
    # 1) 숏만 들고 있음(사용자 화면과 같은 상태)
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:SHORT']=dict(a=-.8,e=p+4)
    b,c,g,E=go(pw,w,scale=3);R,SAY,Bn,T,L,last=kit(g,B)
    OK('숏만 있을 때: 숏 손익과 평단, 오른쪽에 ⇄ 롱 단추','숏' in R() and '⇄ 롱' in R() and '보기' not in R() and f'{p+4:,.2f}' in R(),R())
    q=g.evaluate("(()=>{const s=document.querySelector('#qk .a>span'),i=s.querySelector('.sw'),a=s.getBoundingClientRect(),b=i.getBoundingClientRect();return [a.left,a.right,b.left,b.right,b.height,s.scrollWidth-s.clientWidth]})()");OK('⇄ 롱 단추가 잘리지 않고 다 보임',q[3]<=q[1]+.6 and q[2]>=q[0] and q[4]>=16,q)
    OK('바꾸기 전 단추는 전과 같음(초록=숏정리, 빨강=숏)','숏정리' in L('buy') and L('sell').endswith('숏') and Bn('half').is_enabled(),(L('buy'),L('sell')))
    if SHOT:g.screenshot(path=SHOT+'_1.png')
    g.click('#qk .a>span');g.wait_for_timeout(400)
    OK('윗줄을 누르면 롱 쪽(빈 쪽)으로: "롱 없음"과 ⇄ 숏 보기','롱 없음' in R() and '⇄ 숏 보기' in R(),R());OK('안내 말이 뜸(숏은 그대로 두고 롱을 새로)','숏은 그대로' in SAY() and '롱을 새로' in SAY(),SAY())
    OK('롱 쪽: 초록 단추가 "틱 롱"으로 바뀌고 눌림',L('buy')=='1 틱 롱' and all(Bn('buy',n).is_enabled() for n in(1,2,3)),L('buy'));OK('롱 쪽: 빨강 단추는 "롱정리"로 꺼져 있음(숏을 잘못 늘리지 않게)','롱정리' in L('sell') and not any(Bn('sell',n).is_enabled() for n in(1,2,3)),L('sell'))
    OK('롱 쪽(빈 쪽)에서는 반 정리·시장가 정리·전부 정리가 꺼져 있음(숏을 잘못 정리하지 않게)',not Bn('half').is_enabled() and not Bn('close').is_enabled() and not Bn('all').is_enabled())
    if SHOT:g.screenshot(path=SHOT+'_2.png')
    n0=len(B['ord']);T('buy',1);o=last();OK('틱 롱 1개: 매수, LONG 쪽, 맨 앞 매수호가',len(B['ord'])==n0+1 and o['side']=='BUY' and o['positionSide']=='LONG' and o['type']=='LIMIT' and abs(float(o['price'])-w.px)<1e-9,o)
    OK('숏은 그대로',B['pos']['ZECUSDT:SHORT']['a']==-.8 and 'ZECUSDT:LONG' not in B['pos'],B['pos']);OK('걸어 둔 동안: "롱 주문 걸어 둠", 빨강은 대기','롱 주문 걸어 둠' in R() and '대기' in L('sell') and not Bn('sell',1).is_enabled(),(R(),L('sell')))
    g.click('#qk .a>span');g.wait_for_timeout(400);OK('숏 쪽으로 돌아오면 숏 단추 그대로, 롱 주문은 숏 물량으로 안 셈','숏' in R().split('⇄')[0] and '숏정리' in L('buy') and L('sell').endswith('숏') and '주문 취소 1' in Bn('cancel').inner_text(),(R(),L('buy'),Bn('cancel').inner_text()))
    g.click('#qk .a>span');g.wait_for_timeout(400);w.feed(w.px-.5);g.wait_for_timeout(1500)
    OK('롱이 체결되면 롱·숏 같이 든 화면(롱 쪽)','롱' in R().split('⇄')[0] and '숏 보기' in R() and B['pos']['ZECUSDT:LONG']['a']>0 and '롱정리' in L('sell') and Bn('sell',1).is_enabled(),(R(),L('sell'),B['pos']))
    if SHOT:g.screenshot(path=SHOT+'_3.png')
    # 롱을 시장가로 정리하면 다시 숏만: 빈 쪽 보기가 되살아나지 않음
    T('close',None,300);T('close',None,2200);OK('롱을 정리하면 숏만 남은 보통 화면으로(빈 쪽 보기가 저절로 안 켜짐)','ZECUSDT:LONG' not in B['pos'] and '숏' in R().split('⇄')[0] and '⇄ 롱' in R() and '없음' not in R() and '숏정리' in L('buy'),(R(),L('buy'),B['pos']))
    OK('오류 없음 1',not E,E[:3]);b.close()
    # 2) 시장가로 반대쪽 열기, 들고 있던 쪽이 없어지면 보통 화면
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:SHORT']=dict(a=-.8,e=p+4)
    b,c,g,E=go(pw,w,scale=3);R,SAY,Bn,T,L,last=kit(g,B);g.click('#qk .a>span');g.wait_for_timeout(300);g.click('#qk [data-m="1"]');g.wait_for_timeout(200)
    OK('시장가 롱 단추','시장 롱' in L('buy',2),L('buy',2));T('buy',2,1800);o=last();OK('시장가 롱 2개: LONG 쪽이 새로 생기고 숏은 그대로',o['type']=='MARKET' and o['positionSide']=='LONG' and B['pos'].get('ZECUSDT:LONG',{}).get('a',0)>0 and B['pos']['ZECUSDT:SHORT']['a']==-.8,(o,B['pos']))
    OK('같이 든 화면으로 넘어감','롱' in R().split('⇄')[0] and '숏 보기' in R(),R());b.close()
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:SHORT']=dict(a=-.8,e=p+4)
    b,c,g,E=go(pw,w,scale=3);R,SAY,Bn,T,L,last=kit(g,B);g.click('#qk .a>span');g.wait_for_timeout(400);B['pos'].pop('ZECUSDT:SHORT');g.wait_for_timeout(2600)
    OK('빈 쪽을 보는 중에 숏이 없어지면(거래소에서 정리) 보통 빈 화면: 롱·숏 둘 다 진입','포지션 없음' in R() and L('buy')=='1 틱 롱' and L('sell')=='1 틱 숏' and Bn('sell',1).is_enabled(),(R(),L('buy'),L('sell')));b.close()
    # 3) 롱만 들고 있을 때는 반대로
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:LONG']=dict(a=1.2,e=p-6)
    b,c,g,E=go(pw,w,scale=3);R,SAY,Bn,T,L,last=kit(g,B);OK('롱만 있을 때: ⇄ 숏 단추','롱' in R() and '⇄ 숏' in R() and '롱정리' in L('sell'),R())
    g.click('#qk .a>span');g.wait_for_timeout(400);OK('숏 쪽(빈 쪽): 빨강이 "틱 숏", 초록은 숏정리로 꺼짐','숏 없음' in R() and L('sell')=='1 틱 숏' and Bn('sell',1).is_enabled() and '숏정리' in L('buy') and not Bn('buy',1).is_enabled(),(R(),L('buy'),L('sell')))
    T('sell',1);o=last();OK('틱 숏 1개: 매도, SHORT 쪽',o['side']=='SELL' and o['positionSide']=='SHORT' and B['pos']['ZECUSDT:LONG']['a']==1.2,o);OK('오류 없음 3',not E,E[:3]);b.close()
    # 4) 단방향 계정은 전과 똑같음(단추 없음, 눌러도 안 바뀜)
    w=World();B=w.b;p=w.px;B['pos']['ZECUSDT']=dict(a=-.8,e=p+4)
    b,c,g,E=go(pw,w,scale=3);R,SAY,Bn,T,L,last=kit(g,B);OK('단방향 계정: ⇄ 단추 없음','⇄' not in R() and '숏' in R(),R());g.click('#qk .a>span');g.wait_for_timeout(400);OK('단방향 계정: 윗줄을 눌러도 그대로','없음' not in R() and '숏정리' in L('buy') and L('sell').endswith('숏'),(R(),L('buy')));OK('오류 없음 4',not E,E[:3]);b.close()
    # 5) PC
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:SHORT']=dict(a=-.8,e=p+4)
    b,c,g,E=go(pw,w,vp=(1440,860),pc=True);TX=lambda s='#qk':g.inner_text(s).replace('\n',' ');Bn=lambda k,n=None:g.locator(f'#qk [data-k={k}]'+(f'[data-n="{n}"]' if n else ''))
    OK('PC 숏만 있을 때: 카드에 ⇄ 롱 단추',g.locator('#qk .p1 .sw').is_visible() and '롱' in g.inner_text('#qk .p1 .sw'),TX('#qk .p1'))
    g.click('#qk .p1 .sw');g.wait_for_timeout(400);OK('PC 롱 쪽(빈 쪽): "롱 없음 ⇄ 숏 보기", 롱 단추 켜짐, 숏 쪽 단추와 정리는 꺼짐','롱 없음' in TX('#qk .pe') and '숏 보기' in TX('#qk .pe') and Bn('buy',1).is_enabled() and not Bn('sell',1).is_enabled() and not Bn('close').is_enabled(),(TX('#qk .pe'),TX('#qk .by'),TX('#qk .sl')))
    if SHOT:g.screenshot(path=SHOT+'_pc.png')
    Bn('buy',1).click();g.wait_for_timeout(1100);o=list(B['ord'].values())[-1];OK('PC 틱 롱 1개: LONG 쪽 매수',o['side']=='BUY' and o['positionSide']=='LONG',o)
    g.click('#qk .pe span');g.wait_for_timeout(400);OK('PC 빈 카드를 누르면 숏 쪽으로 돌아옴',g.locator('#qk .pp').is_visible() and '숏' in TX('#qk .p1'),TX('#qk .cd'));OK('오류 없음 5',not E,E[:3]);b.close()
print('결과',OKN)
