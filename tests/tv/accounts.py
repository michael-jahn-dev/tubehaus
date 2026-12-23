"""TV: several people in one browser: switching, adding, signing out, "Who's watching?". Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    c=await ctx(b,1920,1080,TV); p=await pg(c)
    await p.goto(O+"/"); await p.wait_for_timeout(1500); await login(p,"mija")
    ok("ein Konto: keine Auswahl",not await who(p)); ok("ein Konto: Leisteneintrag",await p.locator("#mguide .me").count()==1)
    await p.evaluate("localStorage.setItem('yt.sh',JSON.stringify(['mija sucht']))")
    await p.click("#mguide .me"); await p.wait_for_timeout(300); await p.screenshot(path=SHOT+"t_menu1.png")
    await p.click("#who [data-add]"); await p.wait_for_url("**/login?add=1*"); await p.wait_for_timeout(2500); await p.screenshot(path=SHOT+"t_add.png")
    await p.keyboard.press("Escape"); await p.wait_for_url(O+"/"); await p.wait_for_timeout(1200)
    ok("Abbrechen: Auswahl",await who(p)==1); await p.keyboard.press("Escape"); ok("Abbrechen: weiter mija",await me(p)==["mija",["mija"]]); ok("th_add weg",not [k for k in await c.cookies(O+"/api/p/auth/me") if k["name"]=="th_add"])
    await p.click("#mguide .me"); await p.click("#who [data-add]"); await p.wait_for_url("**/login?add=1*"); await p.wait_for_timeout(1500); await login(p,"meja")
    await p.wait_for_timeout(1500)
    ok("zweites Konto",await me(p)==["meja",["mija","meja"]],await me(p)); ok("nach Hinzufügen keine Auswahl",not await who(p))
    ok("Suchen getrennt",await p.evaluate("localStorage.getItem('yt.sh')") is None); ok("Leisteneintrag",await p.locator("#mguide .me").count()==1)
    for w,h in ((1920,1080),(1280,720)):
      await p.set_viewport_size({"width":w,"height":h})
      for sc in (0,150,300):
        await p.evaluate(f"scrollTo(0,{sc})"); await p.wait_for_timeout(200); await p.focus("#mguide a[data-r=home]")
        seq=[]
        for _ in range(6): await p.keyboard.press("ArrowDown"); seq.append(await p.evaluate("document.activeElement.dataset.r||document.activeElement.className"))
        ok(f"Leiste runter {w} {sc}",seq[-1]=="me",seq); await p.focus("#mguide .me"); await p.keyboard.press("ArrowUp"); ok("Leiste hoch",await p.evaluate("document.activeElement.dataset.r")=="settings")
        await p.keyboard.press("ArrowRight"); ok("rechts in die Videos",await p.evaluate("!!document.activeElement.closest('#page')"))
    await p.set_viewport_size({"width":1920,"height":1080}); await p.evaluate("scrollTo(0,0)"); await p.wait_for_timeout(200)
    await p.focus("#mguide a[data-r=settings]"); await p.keyboard.press("ArrowDown"); ok("Leiste per Pfeil erreichbar",await p.evaluate("document.activeElement.className")=="me",await p.evaluate("document.activeElement.outerHTML.slice(0,90)"))
    await p.screenshot(path=SHOT+"t_rail.png")
    await p.keyboard.press("Enter"); await p.wait_for_timeout(300); ok("Auswahl aus Leiste",await who(p)==1)
    await p.keyboard.press("Escape"); ok("Zurück schließt",not await who(p)); ok("Fokus zurück",await p.evaluate("document.activeElement.className")=="me")
    await p.reload(); await p.wait_for_timeout(1500); ok("Neu laden fragt nicht",not await who(p))
    # Kaltstart
    p2=await pg(c); await p.close(); await p2.goto(O+"/"); await p2.wait_for_timeout(2500); p=p2
    ok("Kaltstart fragt",await who(p)==1); ok("letztes Konto vorausgewählt",await p.evaluate("document.activeElement.dataset.u")=="meja")
    await p.screenshot(path=SHOT+"t_who.png")
    ok("Kaltstart Zurück = App zu",await p.evaluate("window.__tvBack()")=="exit")
    async def plus(how):
      await p.click("#who [data-add]"); await p.wait_for_url("**/login?add=1*"); await p.wait_for_timeout(1500)
      if how=="key": await p.keyboard.press("Escape")
      elif how=="code": await p.click(".cvbtns button:has-text('Abbrechen')")
      else: await p.click(".cvbtns button:has-text('ander')"); await p.click("#back")
      await p.wait_for_url(O+"/"); await p.wait_for_timeout(1800)
    for how in ("key","code","form"):
      await plus(how); ok("+ abbrechen -> Auswahl "+how,await who(p)==1); ok("muss beantwortet werden",await p.evaluate("window.__tvBack()")=="exit")
    await p.keyboard.press("Enter"); await p.wait_for_timeout(300); ok("gleiches Konto: sofort da",not await who(p) and (await me(p))[0]=="meja")
    await p.click("#mguide .me"); await plus("key"); ok("aus Leiste: Auswahl, schliessbar",await who(p)==1); await p.keyboard.press("Escape"); ok("zu",not await who(p))
    await p.reload(); await p.wait_for_timeout(1500); ok("danach Neuladen fragt nicht",not await who(p))
    await p.click("#mguide .me"); await p.keyboard.press("ArrowLeft"); await p.keyboard.press("Enter"); await p.wait_for_timeout(3000)
    ok("Wechsel",(await me(p))[0]=="mija"); ok("Suchen zurück",await p.evaluate("localStorage.getItem('yt.sh')")=='["mija sucht"]'); ok("nach Wechsel keine Auswahl",not await who(p))
    # Abwesenheit
    hide="h=>{Object.defineProperty(document,'hidden',{value:h,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"
    skip="ms=>{const r=Date.now;window.__off=(window.__off||0)+ms;if(!window.__r){window.__r=r;Date.now=()=>window.__r()+window.__off}}"
    await p.evaluate(hide,True); await p.evaluate(skip,60*60e3); await p.evaluate(hide,False); ok("1 h weg: nein",not await who(p))
    await p.evaluate(hide,True); await p.evaluate(skip,121*60e3); await p.evaluate(hide,False); ok("2 h weg: ja",await who(p)==1)
    await p.keyboard.press("Enter")
    # abmelden
    await p.goto(O+"/settings"); await p.wait_for_timeout(2500); await p.evaluate("document.querySelector('.sx-acct .logout').click()"); await p.wait_for_timeout(3000)
    ok("Abmelden fragt",await who(p)==1); ok("Abmelden lässt meja",await me(p)==["meja",["meja"]]); await p.screenshot(path=SHOT+"t_out.png")
    await p.keyboard.press("Enter"); await p.goto(O+"/settings"); await p.wait_for_timeout(2500); await p.evaluate("document.querySelector('.sx-acct .logout').click()"); await p.wait_for_url("**/login"); ok("letztes Abmelden: Login",True)
    # PC
    for th in ("dark","light"):
      c=await ctx(b,1440,900,None,th); p=await pg(c); await p.goto(O+"/"); await login(p,"mija")
      await p.click("#acct"); await p.click("#popup [data-a=who-add]"); await p.wait_for_url("**/login?add=1*"); await p.wait_for_timeout(1200)
      if th=="dark": await p.screenshot(path=SHOT+"t_addpc.png")
      await login(p,"meja"); p3=await pg(c); await p3.goto(O+"/"); await p3.wait_for_timeout(1500); ok("PC fragt nicht",not await who(p3))
      await p.click("#acct"); await p.wait_for_timeout(300); await p.screenshot(path=SHOT+f"t_pc_{th}.png")
      await p.click("#popup [data-a='who:mija']"); await p.wait_for_timeout(2500); ok("PC Wechsel",(await me(p))[0]=="mija")
      ok("anderer Tab folgt",await p3.evaluate("document.querySelector('#acct').getAttribute('aria-label')")=="Konto: mija",await p3.evaluate("document.querySelector('#acct').outerHTML"))
      if th=="light": await p.evaluate("sessionStorage.setItem('yt.whoMust','1')"); await p.reload(); await p.wait_for_timeout(1500); await p.screenshot(path=SHOT+"t_who_light.png")
    c=await ctx(b,390,844,None); p=await pg(c); await p.goto(O+"/"); await login(p,"mija"); await p.evaluate("sessionStorage.setItem('yt.whoMust','1')"); await p.reload(); await p.wait_for_timeout(1500); await p.screenshot(path=SHOT+"t_who_phone.png")
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
