# 걸어 둔 익절·손절이 앱을 껐다 켜도 그대로인지(2027-01-02 사용자: "걸고 껐다 켜면 없어져 있어"). 한쪽 계정, 양방향 롱만, 양방향 롱·숏 같이
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
exec(open(os.path.join(HERE,'t6.py'),encoding='utf-8').read().split('\nsv=serve()')[0].split('from h import *')[1])   # HW: 양방향 가짜 바이낸스
sv=serve()
def kit(g,c):
    cd=c.new_cdp_session(g)
    def ys(k):
        a=g.evaluate("k=>{const r=[];for(let y=0;y<900;y+=1)if(TR.grip.hit(y,6)===k)r.push(y);return r}",k);bb=g.locator('#c').bounding_box();G=[]
        for y in a:
            if G and y-G[-1][-1]<=1:G[-1].append(y)
            else:G.append([y])
        return [bb['y']+(q[0]+q[-1])/2 for q in G]
    def drag(y,dy,x=150,n=14):
        P=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':q});P('touchStart',[{'x':x,'y':y}])
        for i in range(1,n+1):P('touchMove',[{'x':x,'y':y+dy*i/n}]);g.wait_for_timeout(16)
        g.wait_for_timeout(200);P('touchEnd',[]);g.wait_for_timeout(400)
    def put(y,dy):
        drag(y,dy);t=g.inner_text('#qo .c p') if g.locator('#qo .c').is_visible() else '';g.tap('#qo [data-y="1"]');g.wait_for_timeout(1400);return t
    tps=lambda:json.loads(g.evaluate("localStorage['trd-b']||'{}'")).get('tps',{})
    lines=lambda:(len(ys('tp')),len(ys('sl')))
    return ys,put,tps,lines
def again(g,wt=4500):g.reload();g.wait_for_timeout(wt)
with sync_playwright() as pw:
    # 1) 양방향 계정, 롱·숏 같이(사용자 화면과 같은 상태)
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:LONG']=dict(a=1.2,e=p+9);B['pos']['ZECUSDT:SHORT']=dict(a=-.6,e=p-6)
    b,c,g,E=go(pw,w);ys,put,tps,lines=kit(g,c);R=lambda:g.inner_text('#qk .a').replace('\n',' ')
    yl=sorted(ys('new'))[0];t1=put(yl,120);t2=put(sorted(ys('new'))[0],-90)
    a=list(B['alg'].values());OK('롱에 손절과 익절을 걸음(양방향)',len(a)==2 and {x['type'] for x in a}=={'STOP_MARKET','TAKE_PROFIT_MARKET'} and all(x['positionSide']=='LONG' for x in a),(t1,t2,a))
    k0=tps();l0=lines();OK('걸자마자: 줄 2개가 보이고 이 기기에 적힘',l0==(1,1) and set(k0.get('ZECUSDT:long',k0.get('ZEC:long',{})).keys())>={'tp','sl'},(l0,k0))
    again(g);ys,put,tps,lines=kit(g,c);OK('껐다 켠 직후: 익절·손절 줄이 그대로 보임',lines()==(1,1),(lines(),tps()));OK('껐다 켠 직후: 거래소의 익절·손절도 그대로(지우지 않음)',len(B['alg'])==2,B['alg'])
    g.wait_for_timeout(24000);OK('25초 지나도(10초마다 도는 정리 두 번) 그대로',lines()==(1,1) and len(B['alg'])==2 and tps()==k0,(lines(),len(B['alg']),tps()))
    g.tap('#qk .a>span');g.wait_for_timeout(700);OK('숏 쪽으로 바꿔 보면 롱의 줄은 안 보이고 기록은 그대로',tps()==k0 and len(B['alg'])==2,(R(),tps()));g.tap('#qk .a>span');g.wait_for_timeout(700);OK('롱 쪽으로 돌아오면 다시 보임',lines()==(1,1),lines())
    again(g);again(g);ys,put,tps,lines=kit(g,c);OK('두 번 더 껐다 켜도 그대로',lines()==(1,1) and len(B['alg'])==2 and tps()==k0,(lines(),len(B['alg'])))
    # 숏을 다 정리해도 롱의 익절·손절은 남아야 함
    B['pos'].pop('ZECUSDT:SHORT');g.wait_for_timeout(14000);OK('숏만 없어져도 롱의 익절·손절은 그대로',lines()==(1,1) and len(B['alg'])==2 and tps()==k0,(lines(),B['alg'],tps()))
    # 주문 버튼을 끈 채로 켜도 지우지 않음
    g.evaluate("localStorage.tron=''");again(g,14000);OK('주문 버튼을 꺼 둔 채로 켜도 기록과 거래소 주문이 그대로',tps()==k0 and len(B['alg'])==2,(tps(),B['alg']));g.evaluate("localStorage.tron='1'");again(g);ys,put,tps,lines=kit(g,c);OK('다시 켜면 줄이 보임',lines()==(1,1),lines())
    # 인터넷이 끊긴 채로 켜도(포지션을 못 읽음) 지우지 않음
    B['mute']=True;again(g,13000);OK('거래소가 답이 없을 때 켜도 기록을 안 지움',tps()==k0 and len(B['alg'])==2,(tps(),len(B['alg'])));B['mute']=False;g.wait_for_timeout(9000)
    OK('오류 없음(양방향)',not E,E[:3]);b.close()
    # 2) 양방향 계정, 롱만
    w=HW();B=w.b;B['hedge']=True;p=w.px;B['pos']['ZECUSDT:LONG']=dict(a=1.2,e=p+9)
    b,c,g,E=go(pw,w);ys,put,tps,lines=kit(g,c);put(ys('new')[0],120);k0=tps();OK('롱만(양방향): 손절 걸림',lines()==(0,1) and len(B['alg'])==1,(lines(),B['alg']))
    again(g);ys,put,tps,lines=kit(g,c);g.wait_for_timeout(22000);OK('롱만(양방향): 껐다 켜고 25초 뒤에도 그대로',lines()==(0,1) and len(B['alg'])==1 and tps()==k0,(lines(),B['alg'],tps()));OK('오류 없음(롱만)',not E,E[:3]);b.close()
    # 3) 한쪽(단방향) 계정
    w=World();B=w.b;p=w.px;B['pos']['ZECUSDT']=dict(a=1.2,e=p+9)
    b,c,g,E=go(pw,w);ys,put,tps,lines=kit(g,c);put(ys('new')[0],120);put(ys('new')[0],-90);k0=tps();OK('한쪽 계정: 익절·손절 걸림',lines()==(1,1) and len(B['alg'])==2,(lines(),B['alg']))
    again(g);ys,put,tps,lines=kit(g,c);g.wait_for_timeout(22000);OK('한쪽 계정: 껐다 켜고 25초 뒤에도 그대로',lines()==(1,1) and len(B['alg'])==2 and tps()==k0,(lines(),B['alg'],tps()));OK('오류 없음(한쪽)',not E,E[:3]);b.close()
print('결과',OKN)
