"""What the TV checks share: a browser that says it is an LG TV, signing in, and ok(name, true or false)."""
import asyncio,json,os,shutil,urllib.request
from playwright.async_api import async_playwright
O="http://localhost:8080"; TV="Mozilla/5.0 (Web0S; Linux/SmartTV) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
PW=os.environ.get("TV_PW","testtest12"); SHOT=os.environ.get("TV_SHOTS","/tmp")+"/"
CHROME=os.environ.get("CHROME") or next((x for x in map(shutil.which,("google-chrome","chromium","chromium-browser")) if x),None); bad=[]
def ok(n,c,x=""):
    print("ok  " if c else "FAIL",n,x if not c else "");
    if not c: bad.append(n)
async def ctx(b,w,h,ua=None,theme="dark"):
    c=await b.new_context(viewport={"width":w,"height":h},user_agent=ua,locale="de-DE",service_workers="block")
    await c.add_init_script("localStorage.kofiNever=1;localStorage.getItem('yt.settings')||localStorage.setItem('yt.settings',JSON.stringify({lang:'de',theme:'%s',homeTrending:false,tvHinted:true}));"%theme)
    return c
async def pg(c):
    p=await c.new_page(); p.on("pageerror",lambda e:(print("PAGEERR",str(e)[:300]),bad.append("pageerror")))
    return p
async def login(p,u):
    if await p.locator(".cvbtns").count(): await p.click(".cvbtns button:has-text('ander')")
    await p.fill("#u",u); await p.fill("#p",PW); await p.click("#go"); await p.wait_for_url(O+"/"); await p.wait_for_timeout(1500)
who=lambda p:p.locator("#who").count()
me=lambda p:p.evaluate("fetch('/api/p/auth/me').then(r=>r.json()).then(d=>[d.user,d.people])")
