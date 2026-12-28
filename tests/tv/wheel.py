"""TV: the wheel of the LG remote; the old page never shows while it starts. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija"); await p.wait_for_timeout(1500)
    Y=lambda:p.evaluate("scrollY")
    async def wheel(n): 
        await p.mouse.move(900,600); y=await Y(); await p.mouse.wheel(0,400); await p.wait_for_timeout(500); d=await Y()-y; ok("Rad "+n,d>50,(d,await p.evaluate("[document.body.className,document.documentElement.className,getComputedStyle(document.body).overflow,getComputedStyle(document.documentElement).overflow,document.documentElement.scrollHeight]"))); 
    await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(1800); await wheel("Liste"); await p.click(".card .th >> nth=4"); await p.wait_for_timeout(2500); await p.keyboard.press("Escape"); await p.wait_for_timeout(1500); await wheel("nach Video")
    await p.click("#mguide .me"); await p.keyboard.press("Escape"); await p.evaluate("scrollTo(0,0)"); await wheel("nach Auswahl")
    for r in ("/settings","/feed/you","/feed/subscriptions"):
        await p.goto(O+r); await p.wait_for_timeout(1800); await wheel(r)
    await p.goto(O+"/watch?v=vid00000003"); await p.wait_for_timeout(3000); await p.keyboard.press("ArrowDown"); await p.keyboard.press("ArrowDown"); await p.wait_for_timeout(400); await p.mouse.move(1500,600); await p.evaluate("document.querySelector('#tvd .txt-more')?.click()"); await p.evaluate("document.querySelector('#tvd .tvd-p').scrollTop=0"); await p.mouse.wheel(0,300); await p.wait_for_timeout(400); ok("Rad Details",await p.evaluate("document.querySelector('.tvd-p').scrollTop")>50)
    # erstes Bild beim Laden: nie die normale Oberflaeche
    await p.add_init_script("""(()=>{window.__see=[];const f=()=>{const m=document.querySelector('#mast'),b=document.body;if(m&&b){const v=getComputedStyle(b).visibility!=='hidden'&&getComputedStyle(m).display!=='none'&&m.getBoundingClientRect().height>0;const r=document.querySelector('#mguide');__see.push([Math.round(performance.now()),v,getComputedStyle(b).visibility,r?r.children.length:0])}if(performance.now()<3000)requestAnimationFrame(f)};f()})()""")
    s=await c.new_cdp_session(p); await s.send("Emulation.setCPUThrottlingRate",{"rate":6}); await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(5000)
    see=await p.evaluate("__see"); ok("nie alte Oberflaeche",not any(x[1] for x in see) and len(see)>5,[x for x in see if x[1]][:3]); vis=[x for x in see if x[2]!="hidden"]; ok("erst sichtbar, wenn Leiste steht",vis and vis[0][3]>=8,vis[:2]); print("  sichtbar nach ms",vis[0][0] if vis else None)
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
