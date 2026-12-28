"""TV: a video that is left while it plays goes on in the mini player, and the remote gets there and back. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); await c.add_init_script("if(!localStorage.getItem('yt.t0')){localStorage.setItem('yt.t0','1');localStorage.setItem('yt.tvHold','true');const s=JSON.parse(localStorage.getItem('yt.settings')||'{}');s.miniplayer=false;localStorage.setItem('yt.settings',JSON.stringify(s))}")
    p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija"); await p.wait_for_timeout(1200)
    P=lambda x:p.evaluate(f"(async()=>{{const {{player}}=await import('/y/core.js');const {{settings}}=await import('/y/util.js');return {x}}})()")
    F=lambda:p.evaluate("(()=>{const a=document.activeElement;return a.closest('#mini')?'mini:'+a.className.split(' ')[0]:a.closest('#mguide')?'rail':a.closest('.card')?.dataset.vid||a.className||a.tagName})()")
    S=lambda n:p.screenshot(path=SHOT+f"mini-{n}.png")
    async def k(*a):
        for x in a: await p.keyboard.press(x); await p.wait_for_timeout(130)
    shown=lambda:p.evaluate("document.querySelector('#mini').classList.contains('show')")
    plays=lambda:P("!player.video.paused&&player.video.currentTime>0")
    vid=lambda:P("player.info&&player.info.videoId")
    async def leave(): await k("Escape"); await p.wait_for_timeout(1500)
    async def start(v):
        await p.focus(f"#page .vgrid .card[data-vid={v}] .th"); await k("Enter"); await p.wait_for_timeout(3000)
    async def into():                                   # right until the row ends, and once more
        for n in range(6):
            await k("ArrowRight")
            if (await F()).startswith("mini"): return n
        return -1
    ok("die alte Vorgabe des TVs gilt nicht mehr",await P("settings.miniplayer")==True)

    # leaving
    await start("vid00000004"); ok("läuft groß",await plays() and "/watch" in p.url)
    t0=await P("player.video.currentTime"); await leave()
    ok("Zurück: klein weiter",await shown() and await plays() and await P("player.video.currentTime")>t0,(await shown(),await plays()))
    ok("Fokus auf dem verlassenen Video",await F()=="vid00000004",await F()); ok("nicht mehr bildfüllend",not await p.evaluate("document.body.classList.contains('tvfull')"))
    r=await p.evaluate("(()=>{const r=document.querySelector('#mini').getBoundingClientRect(),v=document.querySelector('#mini video').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom,v.width,v.height]})()")
    ok("unten rechts",r[0]>1200 and r[1]>500 and r[2]<=1920 and r[3]<=1080 and r[4]>400,r); await S("hint")
    # browsing
    seq=[]
    for x in ("ArrowDown","ArrowDown","ArrowLeft","ArrowDown","ArrowUp"): await k(x); seq.append(await F())
    ok("Pfeile bleiben in der Seite",all(x.startswith("vid") for x in seq),seq); ok("spielt dabei",await plays())
    for _ in range(3): await k("ArrowUp")
    bad_=[]
    for _ in range(9):                                  # down the right column
        await k("ArrowRight","ArrowRight")
        if (await F()).startswith("mini"): await k("Escape")
        await p.wait_for_timeout(450)
        o=await p.evaluate("(()=>{const a=document.activeElement.closest('.card');if(!a)return 0;const r=a.getBoundingClientRect(),m=document.querySelector('#mini').getBoundingClientRect();return r.right>m.left&&r.left<m.right&&r.bottom>m.top&&r.top<m.bottom?[a.dataset.vid,r.top,r.bottom,m.top]:0})()")
        if o: bad_.append(o)
        await k("ArrowDown")
    ok("Fokus nie unter dem kleinen Video",not bad_,bad_); await S("browse")
    # to it and back
    n=await into(); ok("rechts am Ende der Reihe: Mini-Player, zuerst auf groß",n>=0 and await F()=="mini:mp-exp",(n,await F())); await S("focus")
    await k("ArrowDown"); a=await F(); ok("runter: zurück in die Seite",a.startswith("vid"),a)
    await into(); await k("ArrowLeft","ArrowLeft"); ok("links: Pause",(await F())in("mini:mp-play","mini:mp-next"),await F())
    while await F()!="mini:mp-play": await k("ArrowLeft")
    await k("Enter"); await p.wait_for_timeout(200); ok("OK: Pause",not await plays()); await k("Enter"); await p.wait_for_timeout(300); ok("OK: weiter",await plays())
    await k("ArrowLeft"); ok("ganz links: zurück in die Seite",(await F()).startswith("vid"),await F())
    await into(); await k("Escape"); ok("Zurück: in die Seite",(await F()).startswith("vid") and await shown(),await F())
    await k("ContextMenu"); await p.wait_for_timeout(200); ok("Menütaste: Menü der Karte",await p.locator("#popup.show").count()==1); await k("Escape")
    # large again, without a new start
    t0=await P("player.video.currentTime"); await into(); await k("Enter"); await p.wait_for_timeout(1500)
    ok("OK: wieder groß","/watch?v=vid00000004" in p.url and await p.evaluate("document.body.classList.contains('tvfull')") and not await shown(),p.url)
    ok("an derselben Stelle",0<await P("player.video.currentTime")-t0<4 and await plays()); await k("ArrowUp"); ok("Leiste wie immer",await p.evaluate("document.activeElement.dataset.b")=="play"); await S("large"); await k("Escape")
    # over other pages
    await k("ArrowUp","ArrowDown"); await p.wait_for_timeout(500); ok("Details offen",await p.locator("#tvd").count()==1)
    await k("ArrowLeft"); await p.evaluate("document.querySelector('.tvd-l [data-l]').focus()"); await k("Enter"); await p.wait_for_timeout(2500)
    ok("Kanal aus den Details: klein weiter","/channel/" in p.url and await shown() and await plays(),p.url); ok("Fokus in der Seite",(await F())!="BODY" and "ytp" not in await F() and not (await F()).startswith("mini"),await F()); await S("channel")
    await p.evaluate("import('/y/core.js').then(m=>m.navigate('/settings'))"); await p.wait_for_timeout(1500); ok("Einstellungen: klein weiter",await shown() and await plays()); await S("settings")
    # another video takes its place
    await p.evaluate("import('/y/core.js').then(m=>m.navigate('/'))"); await p.wait_for_timeout(2000); await start("vid00000003")
    ok("anderes Video: groß, das kleine weg",await vid()=="vid00000003" and not await shown() and await plays() and "/watch" in p.url,await vid())
    # paused: left for good
    await k("Enter"); await k("Escape"); await leave(); ok("pausiert verlassen: kein Mini-Player",not await shown() and await vid() is None)
    # its end
    await start("vid00000002"); await leave(); await P("(settings.autoplay=true,player.seek(player.video.duration-1.5))"); await p.wait_for_timeout(3500); f=await F()
    ok("Ende: Countdown klein, Fokus bleibt",await p.locator("#mini .ytp-end.show").count()==1 and f.startswith("vid"),f); await S("next"); await p.wait_for_timeout(10000)
    ok("nächstes Video klein",await shown() and await vid()!="vid00000002" and await plays() and "/watch" not in p.url,await vid())
    await P("(settings.autoplay=false,player.seek(player.video.duration-1.5))"); await p.wait_for_timeout(3500); ok("ohne Autoplay: am Ende weg",not await shown())
    # closing it
    await start("vid00000001"); await leave(); await into(); await k("ArrowRight"); ok("rechts: Schließen",await F()=="mini:mp-close",await F()); await k("Enter"); await p.wait_for_timeout(300)
    ok("geschlossen",not await shown() and await vid() is None); ok("Fokus zurück in der Seite",(await F()).startswith("vid"),await F())
    await k("ArrowRight","ArrowRight","ArrowRight"); ok("ohne Mini-Player endet die Reihe",(await F()).startswith("vid"),await F())
    # the first screen: Back closes the mini player before the app
    p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(2000); await start("vid00000005"); await leave(); n=await p.evaluate("window.__tvBack()"); ok("erster Bildschirm: Zurück schließt erst das Video",n=="ok" and not await shown(),n)
    ok("dann die App",await p.evaluate("window.__tvBack()")=="exit")
    # switched off, it stays off
    await P("settings.miniplayer=false"); await p.reload(); await p.wait_for_timeout(2000); await start("vid00000006"); await leave(); ok("in den Einstellungen aus: aus",not await shown() and await P("settings.miniplayer")==False)
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
