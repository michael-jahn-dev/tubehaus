"""TV: lists, the end card, Shorts, pictures, a guest, no connection. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); p=await pg(c); await p.goto(O+"/login?r=%2F"); await p.wait_for_timeout(1200); await login(p,"mija"); await p.wait_for_timeout(1500)
    async def k(*a,w=140):
        for x in a: await p.keyboard.press(x); await p.wait_for_timeout(w)
    F=lambda:p.evaluate("(()=>{const a=document.activeElement;return (a.closest('#mguide')?'rail:':'')+(a.closest('.card')?.dataset.vid||'')+'|'+(a.innerText||a.id||'').trim().slice(0,30)+'|'+a.className})()")
    S=lambda n:p.screenshot(path=SHOT+f"n{n}.png")
    P=lambda x:p.evaluate(f"(async()=>{{const {{player}}=await import('/y/core.js');return {x}}})()")
    ok("tv.css da",await p.evaluate("!!document.querySelector('#tvcss')?.sheet"))
    # Liste
    await p.goto(O+"/"); await p.wait_for_function("document.querySelectorAll('#page .card[data-vid]').length>8"); print(await p.evaluate("""async()=>{const m=await import('/y/core.js');const u=await import('/y/util.js');const vs=[...m.known.values()].slice(0,8);for(const v of vs)await m.setList('wl',v,true);return m.known.size}""")); await p.wait_for_timeout(800)
    await p.goto(O+"/playlist?list=WL"); await p.wait_for_timeout(2000); await k("ArrowDown","ArrowDown"); await S("list"); print("Liste",await F())
    r=await p.evaluate("""(()=>{const a=document.activeElement,r=a.getBoundingClientRect(),row=a.closest('.plrow'),o=+getComputedStyle(a).outlineWidth.replace('px','')+ +getComputedStyle(a).outlineOffset.replace('px','');const n=row.nextElementSibling.querySelector('.th').getBoundingClientRect(),i=row.querySelector('.idx').getBoundingClientRect(),t=row.querySelector('.t').getBoundingClientRect(),b=(row.querySelector('.by')||t).getBoundingClientRect();return [n.top-r.bottom-o,r.left-o-i.right,t.left-r.right-o,b.left-t.left]})()""")
    ok("Liste: Platz unten/Nummer/Titel, buendig",r[0]>8 and r[1]>8 and r[2]>8 and abs(r[3])<2,r)
    for u,n in (("/results?search_query=nachtzug","res"),("/channel/UC%022d"%3,"chan"),("/feed/history","hist"),("/feed/trending","tre"),("/feed/music","mus"),("/feed/playlists","pls"),("/settings","set"),("/","home")):
        await p.goto(O+u); await p.wait_for_timeout(2900); print(u,await F()); await S(n)
        if n=="hist": ok("leerer Verlauf: nicht loeschen","clear" not in await F(),await F())
        if n=="mus": await k("ArrowDown"); print("  runter:",await F()); await k("ArrowLeft"); print("  links:",await F())
    # Menue
    await p.goto(O+"/"); await p.wait_for_timeout(1800); await p.keyboard.down("Enter"); await p.wait_for_timeout(700); await p.keyboard.up("Enter"); await p.wait_for_timeout(300); await S("menu"); t=await p.locator("#popup").inner_text(); ok("Kachelmenue ohne TV-Senden/Download/Teilen",not any(x in t for x in ("Teilen","TV senden","Herunter")),t.replace("\n"," / ")); print(await F()); await k("Escape")
    # Ende
    async def ende():
        await p.goto(O+"/watch?v=vid00000003"); await p.wait_for_timeout(3500); await P("player.video.currentTime=player.video.duration-1.2"); await p.wait_for_timeout(2600)
    await ende(); await S("end"); ok("Ende: Jetzt abspielen gewaehlt","go" in await F(),await F()); await k("ArrowLeft"); ok("links: Abbrechen","cancel" in await F(),await F()); await k("Enter"); u=p.url; await p.wait_for_timeout(1000); ok("abgebrochen",await p.locator(".ytp-end.show .cnt").count()==0 and p.url==u,await F()); await S("endcan")
    await ende(); await k("Escape"); ok("Zurueck bricht ab",await p.locator(".ytp-end.show .cnt").count()==0 and "vid00000003" in p.url)
    await ende(); await k("Enter"); await p.wait_for_timeout(1500); ok("OK: naechstes","vid00000003" not in p.url,p.url)
    await k("ArrowDown"); await P("player.openMenu('main')"); await p.wait_for_timeout(300); await S("pmenu"); a0=await p.evaluate("(async()=>(await import('/y/util.js')).settings.autoplay)()"); await p.evaluate("document.querySelector('.ytp-menu [data-a=autoplay]').click()"); ok("Autoplay schaltet",a0!=await p.evaluate("(async()=>(await import('/y/util.js')).settings.autoplay)()")); await p.evaluate("document.querySelector('.ytp-menu [data-a=autoplay]').click()")
    # Titel-Einstellungen: DeArrow und "Titel uebersetzen" gelten auch in der Leiste und den Details
    async def brand(r): await r.fulfill(json={"vid00000003":{"titles":[{"title":"Titel von DeArrow","votes":3}],"thumbnails":[]}},headers={"Access-Control-Allow-Origin":"*"})
    async def trans(r): await r.fulfill(json={"t":["Ein Test"]})
    await c.route("**/api/branding/*",brand); await c.route("**/api/p/yt/tr*",trans)
    SET=lambda k,v:p.evaluate("(async([k,v])=>{(await import('/y/util.js')).settings[k]=v})",[k,v]); T=lambda s:p.locator(s).inner_text()
    was=await p.evaluate("(async()=>(await import('/y/util.js')).settings.dearrow)()")
    for an in (True,False):
        await SET("dearrow",an); await p.goto(O+"/watch?v=vid00000003"); await p.wait_for_timeout(3500); await k("ArrowDown"); await p.wait_for_timeout(900); t=await T(".tvb-t"); ok("DeArrow "+("an" if an else "aus")+": Leiste",(t=="Titel von DeArrow")==an,t); await k("ArrowDown"); await p.wait_for_timeout(900); t=await T("#tvd h1"); ok("DeArrow "+("an" if an else "aus")+": Details",(t=="Titel von DeArrow")==an,t)
    await k("Escape"); await SET("trTitles",True); await P("(player.info.title='Это тест',player.setIcons())"); await k("ArrowUp"); await p.wait_for_timeout(1500); t=await T(".tvb-t"); ok("Titel uebersetzen an",t=="Ein Test",t); await SET("trTitles",False); await p.wait_for_timeout(500); t=await T(".tvb-t"); ok("Titel uebersetzen aus: Original",t=="Это тест",t)
    await SET("dearrow",was); await c.unroute("**/api/branding/*"); await c.unroute("**/api/p/yt/tr*")
    # Autoplay in einer Playlist: aus heisst aus
    for an in (False,True):
        await p.goto(O+"/watch?v=vid00000003&list=WL&index=4"); await p.wait_for_timeout(3500); await P("player.openMenu('main')"); await p.wait_for_timeout(300)
        if an!=await p.evaluate("(async()=>(await import('/y/util.js')).settings.autoplay)()"): await p.evaluate("document.querySelector('.ytp-menu [data-a=autoplay]').click()")
        await P("player.closeMenu()"); await P("player.play()"); await P("player.video.currentTime=player.video.duration-1.2"); await p.wait_for_timeout(5000)
        ok("Playlist, Autoplay "+("an: weiter" if an else "aus: bleibt stehen"),("vid00000003" not in p.url)==an and (an or await P("player.ended")),p.url)
    # Shorts
    await p.goto(O+"/shorts"); await p.wait_for_timeout(3000); u=p.url; print("Shorts",u,await F()); await k("ArrowRight"); ok("Shorts rechts: Knoepfe","like" in await F(),await F()); await S("sho"); await k("ArrowDown","ArrowDown"); ok("Kommentare","cmt" in await F(),await F()); await k("Enter"); await p.wait_for_timeout(900); ok("Blatt offen",await p.locator(".sheet").count()==1); await S("sheet"); await k("ArrowDown","Escape"); ok("Blatt zu",await p.locator(".sheet").count()==0); await k("ArrowLeft"); ok("zurueck zum Video","ytp" in await F(),await F()); await k("ArrowDown"); await p.wait_for_timeout(1800); ok("runter: naechster Short",p.url!=u,(u,p.url)); u2=p.url; await k("ArrowUp"); await p.wait_for_timeout(1800); ok("hoch: zurueck",p.url==u,p.url); await k("ArrowLeft"); ok("links: Leiste",(await F()).startswith("rail"),await F()); await k("ArrowRight"); ok("wieder Video","ytp" in await F(),await F())
    # offline
    await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(1500); await c.set_offline(True); await p.evaluate("import('/y/core.js').then(m=>m.navigate('/channel/UC%022d'))"%5); await p.wait_for_timeout(2500); await S("off"); ok("offline: Erneut versuchen gewaehlt","again" in await F(),await F()); await c.set_offline(False); await k("Enter"); await p.wait_for_timeout(1800); ok("wieder da",await p.locator(".again").count()==0)
    # Bild
    await p.goto(O+"/settings"); await p.wait_for_timeout(1800); await p.locator(".sx-cats").scroll_into_view_if_needed(); await S("sb"); await p.locator(".chpic").scroll_into_view_if_needed(); await S("acct"); await p.locator(".chpic").click(); await p.wait_for_timeout(300); await S("face"); print(await F()); await k("ArrowRight","ArrowRight","ArrowRight"); await k("Enter"); await p.wait_for_timeout(2500); ok("Symbol in der Leiste",await p.locator("#mguide .me .face.pic svg").count()==1)
    import base64,io; from PIL import Image
    im=Image.new("RGB",(900,600),"#345"); im.paste("#fc8",(300,150,600,450)); f=io.BytesIO(); im.save(f,"JPEG")
    c2=await ctx(b,1440,900); q=await pg(c2); await q.goto(O+"/login?r=%2F"); await login(q,"mija"); await q.goto(O+"/settings"); await q.wait_for_timeout(1500); await q.locator(".chpic").click(); await q.wait_for_timeout(300); await q.screenshot(path=SHOT+"p_npcface.png"); await q.locator(".pwbtns input[type=file]").set_input_files({"name":"a.jpg","mimeType":"image/jpeg","buffer":f.getvalue()}); await q.wait_for_timeout(2500); ok("PC: Foto",await q.evaluate("document.querySelector('#acct .face img')?.naturalWidth")==256); await q.locator("#acct").click(); await q.wait_for_timeout(300); await q.screenshot(path=SHOT+"p_npc.png")
    await p.goto(O+"/"); await p.wait_for_timeout(1500); ok("TV: Foto da",await p.evaluate("document.querySelector('#mguide .me img')?.naturalWidth")==256)
    await p.evaluate("document.querySelector('#mguide .me').click()"); await p.wait_for_timeout(400); await S("who"); t=await p.locator("#who").inner_text(); guest=__import__("os").environ.get("GUEST")
    ok("Gastkachel nur wenn erlaubt",("Gast" in t)==bool(guest),t)
    if guest:
        await k("ArrowRight","Enter"); await p.wait_for_timeout(2500); ok("Gast aktiv",await p.evaluate("document.querySelector('#mguide .me span[dir]')?.textContent.trim()")=="Gast"); await S("gast"); await p.evaluate("sessionStorage.clear()"); await p.goto(O+"/"); await p.wait_for_timeout(1500); ok("Kaltstart nach Gast fragt",await p.locator("#who").count()==1); await k("ArrowLeft","Enter"); await p.wait_for_timeout(2500); ok("zurueck zu mija",await p.evaluate("document.querySelector('#mguide .me span[dir]')?.textContent.trim()")=="mija")
        await p.evaluate("sessionStorage.clear()"); await p.goto(O+"/"); await p.wait_for_timeout(1500); ok("ein Konto: fragt nicht",await p.locator("#who").count()==0)
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
