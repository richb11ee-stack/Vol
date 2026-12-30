from qk2 import *
with sync_playwright() as pw:
    OK=lambda n,v,x='':print('맞음  ' if v else '★안됨 ',n,'' if v else x)
    b=pw.chromium.launch()
    for w in(375,320):
        c,g,f,E=go(b,{'width':w,'height':812},'index.html',device_scale_factor=3,has_touch=True,is_mobile=True);f.tap('#qb');g.wait_for_timeout(1500);J=lambda:f.evaluate("JSON.parse(localStorage.qkpaper||'{\"pos\":{},\"ord\":[]}')");T=lambda k,n:(f.tap(f'#qk [data-k={k}][data-n="{n}"]'),g.wait_for_timeout(1100));L=lambda:f.evaluate("[...document.querySelectorAll('#qk .g button')].map(b=>b.innerText.replace(/\\n/g,' '))")
        OK(f'{w} 처음엔 틱',f.evaluate("document.querySelector('#qk .k .on').textContent")=='틱' and '틱매수 롱' in L()[0]);f.tap('#qk [data-m="1"]');g.wait_for_timeout(300);OK('시장가로 바뀜',all('시장가' in x for x in L()),L());g.wait_for_timeout(2700);g.screenshot(path=f'mk_{w}_0.png')
        T('buy',2);o=J()['ord'][-1];OK('시장가 롱 2개 바로 체결',o['type']=='MARKET' and o['status']=='FILLED' and abs(float(o['origQty'])*PX['ZEC'][0]-1000)<2,o);OK('안내 글','시장가 롱 2개' in f.inner_text('#qk .t') and '체결' in f.inner_text('#qk .t'),f.inner_text('#qk .t'));g.wait_for_timeout(2500);g.screenshot(path=f'mk_{w}_1.png')
        T('sell',1);o=J()['ord'][-1];OK('시장가 롱정리 1개, 줄이기 전용',o['type']=='MARKET' and o['reduceOnly'] and o['side']=='SELL' and abs(J()['pos']['ZECUSDT']['a']-.616)<.003,(o,J()['pos']))
        f.tap('#qk [data-m=""]');g.wait_for_timeout(300);T('buy',1);OK('다시 틱이면 걸어 둠',J()['ord'][-1]['type']=='LIMIT' and J()['ord'][-1]['status']=='NEW',J()['ord'][-1])
        OK('글씨 안 잘림',f.evaluate("[...document.querySelectorAll('#qk button')].every(b=>b.scrollWidth<=b.clientWidth+1)"));t=f.inner_text('#qk .a>span');OK('손익 보임','$' in t.split('·')[0],t);OK('오류 없음',not E,E);c.close()
    b.close()
