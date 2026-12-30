from qk2 import *
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w in(375,320):
        c,g,f,E=go(b,{'width':w,'height':812},'index.html',device_scale_factor=3,has_touch=True,is_mobile=True);f.tap('#qb');g.wait_for_timeout(1500);f.tap('#qk [data-k=sell][data-n="1"]');g.wait_for_timeout(900);T=lambda:f.evaluate("[...document.querySelectorAll('#qk .g button')].map(b=>[b.innerText.replace(/\\n/g,' '),b.disabled,b.scrollWidth<=b.clientWidth])");print(w,'걸림',T());PX['ZEC'][0]+=.6;g.wait_for_timeout(2200);print(w,'체결',T());g.screenshot(path=f'sh_{w}.png');f.tap('#qk [data-k=buy][data-n="1"]');g.wait_for_timeout(700);PX['ZEC'][0]-=.6;g.wait_for_timeout(2200);print(w,'정리 뒤',T(),f.evaluate("JSON.parse(localStorage.qkpaper).pos"),E);c.close()
    b.close()
