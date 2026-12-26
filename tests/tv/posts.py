"""TV: a channel's posts, and what is in focus keeps its shape. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija"); await p.wait_for_timeout(1200)
    U=O+"/channel/UC%022d/community"%3
    await p.goto(U); await p.wait_for_timeout(2500); await p.screenshot(path=SHOT+"post1.png")
    ix=lambda:p.evaluate("[...document.querySelectorAll('.post')].indexOf(document.activeElement)"); ok("erster Beitrag gewaehlt",await ix()==0,await ix())
    seen=[]
    for i in range(24):
        a=await ix(); r=await p.evaluate("(()=>{const r=document.activeElement.getBoundingClientRect();return [r.top,r.bottom,innerHeight]})()"); ok("Beitrag %d im Bild"%a,r[0]<r[2] and r[1]>0 and (r[0]>=0 or r[1]>=r[2]*.3),r)
        if a not in seen: seen.append(a)
        if a==2: await p.screenshot(path=SHOT+"post2.png")
        await p.keyboard.press("ArrowDown"); await p.wait_for_timeout(650)
    ok("jeder Beitrag erreichbar",seen==list(range(10)),seen)
    await p.goto(U); await p.wait_for_timeout(2500); await p.keyboard.press("ArrowDown"); await p.wait_for_timeout(600)
    for _ in range(3):
        if await ix()<2: await p.keyboard.press("ArrowDown"); await p.wait_for_timeout(700)
    await p.keyboard.press("Enter"); await p.wait_for_timeout(400); ok("Video und Link: Auswahl",await p.locator("#popup.show .mi").count()==2); await p.screenshot(path=SHOT+"post3.png")
    await p.keyboard.press("Escape"); await p.wait_for_timeout(300); ok("Zurueck: wieder der Beitrag",await ix()==2,await ix())
    await p.keyboard.press("Enter"); await p.wait_for_timeout(300); await p.keyboard.press("ArrowDown"); await p.keyboard.press("Enter"); await p.wait_for_timeout(1500); ok("OK oeffnet das Video","/watch" in p.url,p.url)
    await p.goto(U); await p.wait_for_timeout(2500); await p.keyboard.press("Enter"); await p.wait_for_timeout(1500); ok("ein Link: gleich auf","vid00000006" in p.url,p.url)
    # the shape with and without the focus
    for u in ("/","/feed/subscriptions","/channel/UC%022d"%3,"/feed/you","/settings","/feed/history","/results?search_query=nachtzug","/playlist?list=WL","/feed/channels","/watch?v=vid00000003"):
        await p.goto(O+u); await p.wait_for_timeout(2600)
        if "watch" in u: await p.keyboard.press("ArrowDown"); await p.keyboard.press("ArrowDown"); await p.wait_for_timeout(600)
        r=await p.evaluate("""(()=>{document.activeElement.blur();const out={},T=(e)=>{const h=e.getBoundingClientRect().height/2;return ['TopLeft','TopRight','BottomLeft'].map(k=>Math.min(h,parseFloat(getComputedStyle(e)['border'+k+'Radius'])*(getComputedStyle(e)['border'+k+'Radius'].includes('%')?h/50:1)))};
          for(const e of document.querySelectorAll('a[href],button,input,select')){const s=getComputedStyle(e);if(!e.offsetParent||e.disabled||e.closest('#mast,#guide'))continue;const a=T(e),bg=s.backgroundColor;if(a[0]<1)continue;e.focus({preventScroll:true});if(document.activeElement!==e)continue;const d=T(e);e.blur();if(d.some((x,i)=>Math.abs(x-a[i])>1.5))out[e.tagName+'.'+e.className]=[a[0],d[0],(e.innerText||'').slice(0,20)]}return out})()""")
        ok("gleiche Form im Fokus: "+u,not r,r)
    # short messages: bottom right, clear of the player's bar
    TO="(async()=>{(await import('/y/util.js')).toast('Sponsor übersprungen');await new Promise(r=>setTimeout(r,700));const r=document.querySelector('#toast').getBoundingClientRect(),b=document.querySelector('.tvb')?.getBoundingClientRect();return [innerWidth-r.right,innerHeight-r.bottom,r.left,b&&b.height?b.top-r.bottom:null]})()"
    await p.goto(O+"/"); await p.wait_for_timeout(2000); r=await p.evaluate(TO); ok("Meldung rechts unten",40<=r[0]<=56 and 40<=r[1]<=56,r)
    await p.goto(O+"/watch?v=vid00000003"); await p.wait_for_timeout(5500); r=await p.evaluate(TO); ok("im Video rechts unten",40<=r[0]<=56 and 40<=r[1]<=56,r); await p.screenshot(path=SHOT+"to1.png")
    await p.keyboard.press("ArrowDown"); await p.wait_for_timeout(400); r=await p.evaluate(TO); ok("ueber der Player-Leiste",72<=r[0]<=88 and r[3]>0,r); await p.screenshot(path=SHOT+"to2.png")
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
