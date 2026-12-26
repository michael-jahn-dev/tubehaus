"""TV: 4K and seeking with the pictures. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); await c.add_init_script("window.PalmSystem={deviceInfo:JSON.stringify({uhd:true,screenWidth:3840,screenHeight:2160,platformVersion:'10'})}"); await c.add_init_script("(()=>{const s=JSON.parse(localStorage.getItem('yt.settings'));s.nativeLg=false;localStorage.setItem('yt.settings',JSON.stringify(s))})()"); p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija")
    P=lambda x:p.evaluate(f"(async()=>{{const {{player}}=await import('/y/core.js');return {x}}})()")
    async def k(*a):
        for x in a: await p.keyboard.press(x); await p.wait_for_timeout(120)
    H=lambda:P("(player.curTrack()||{}).height")
    U=O+"/watch?v=vid00000004"
    await p.goto(U); await p.wait_for_timeout(5000); ok("normal: gleich 4K",await H()==2160,await H())
    await k("ArrowDown","ArrowUp","ArrowRight","ArrowRight"); await p.wait_for_timeout(200); await p.screenshot(path=SHOT+"p_prev.png"); ok("Vorschau beim Spulen",await p.locator(".ytp-tipimg").is_visible())
    await p.wait_for_timeout(1800); ok("Vorschau danach weg",not await p.locator(".ytp-tipimg").is_visible()); t=await P("player.video.currentTime"); await p.wait_for_timeout(1500); ok("Bild läuft",await P("player.video.currentTime")>t+.5)
    await k("ArrowRight","Escape"); ok("Abbrechen: Vorschau weg",not await p.locator(".ytp-tipimg").is_visible())
    await k("ArrowRight","ArrowDown"); await p.wait_for_timeout(300); ok("Runter: Vorschau weg",not await p.locator(".ytp-tipimg").is_visible())
    await k("ArrowRight"); await p.hover(".tvb [data-b=cc]") if await p.locator(".tvb [data-b=cc]").is_visible() else await p.hover(".tvb [data-b=like]"); await p.wait_for_timeout(200); await p.screenshot(path=SHOT+"p_hover.png")
    await p.goto(U); await p.wait_for_timeout(3000); await k("ArrowDown","ArrowDown"); await p.wait_for_timeout(400); await p.click("#tvd [data-tab=comments]"); await p.wait_for_timeout(800); await p.click("#tvd .cm >> nth=1"); await p.wait_for_timeout(200); ok("Klick klappt Kommentar auf",await p.evaluate("!document.querySelectorAll('#tvd .cm-text')[1].classList.contains('clamp')")); print("  Abo:",await p.locator("#tvd .w-ch .s").inner_text()); await p.evaluate("document.querySelector('#tvd .subbtn').classList.remove('on')"); await p.wait_for_timeout(1200); print('  Abo-Farbe',await p.evaluate("(()=>{const c=getComputedStyle(document.querySelector('#tvd .subbtn'));return [c.color,c.backgroundColor,c.opacity]})()")); await p.hover("#tvd .cm >> nth=0"); await p.screenshot(path=SHOT+"p_hover2.png")
    c=await ctx(b,1440,900); p=await pg(c); await p.goto(O+"/"); await login(p,"mija"); await p.goto(U); await p.wait_for_timeout(2500); ok("PC unbeeinflusst",await H()==2160)
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
