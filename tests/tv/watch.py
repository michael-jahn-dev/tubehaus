"""TV: the player bar, seeking and the details beside the video. Started by run.py."""
from common import *
J="(async f=>{const {player}=await import('/y/core.js');return f(player)})"
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); p=await pg(c)
    await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija")
    P=lambda x:p.evaluate(f"(async()=>{{const {{player}}=await import('/y/core.js');return {x}}})()")
    F=lambda:p.evaluate("(()=>{const a=document.activeElement;return a.dataset.b||a.dataset.tab||(a.dataset.vote&&'v:'+a.dataset.vote)||('subbtn' in a.dataset&&'sub')||a.className||a.tagName})()")
    K=p.keyboard.press
    async def k(*a):
        for x in a: await K(x); await p.wait_for_timeout(120)
    ctl=lambda:P("player.root.classList.contains('ctl')")
    S=lambda n:p.screenshot(path=SHOT+f"{n}.png")
    await p.click(".card[data-vid=vid00000003] .th"); await p.wait_for_timeout(4500)
    ok("spielt",await P("!player.video.paused&&player.video.currentTime>0"),await P("[player.video.error&&player.video.error.message,player.video.src]"))
    ok("Leiste weg",not await ctl())
    await k("Enter"); ok("OK: Pause + Leiste",await P("player.video.paused") and await ctl() and await F()=="play",await F())
    await k("ArrowRight"); print("  neben Play:",await F()); await k("ArrowLeft"); await S("bar")
    seq=[]
    for _ in range(9): await k("ArrowRight"); seq.append(await F())
    print("  Reihe",seq); ok("letzter = Details",seq[-1]=="details")
    await k("ArrowUp"); ok("hoch: Zeitbalken","ytp-prog" in await F()); t0=await P("player.video.currentTime"); await k("ArrowRight","ArrowRight","ArrowRight"); await S("scrub")
    ok("springt erst danach",abs(await P("player.video.currentTime")-t0)<1); await p.wait_for_timeout(1100); ok("30 s vor",abs(await P("player.video.currentTime")-t0-30)<2,await P("player.video.currentTime"))
    await k("ArrowRight","Escape"); ok("Zurück bricht Spulen ab",await ctl() and not await P("player.scrubbing"))
    await k("ArrowDown"); ok("runter: Knöpfe",await F()=="play"); await k("Escape"); ok("Zurück blendet aus",not await ctl())
    await k("Enter"); ok("OK: weiter",not await P("player.video.paused")); await p.wait_for_timeout(3000); ok("nach 3 s noch da",await ctl()); await p.wait_for_timeout(4500); ok("dann weg",not await ctl()); ok("Fokus Video","ytp" in await F(),await F())
    t0=await P("player.video.currentTime"); await k("ArrowLeft"); ok("links 10 s",await P("player.video.currentTime")<t0-7)
    await k("ArrowUp"); ok("hoch zeigt Leiste",await F()=="play" and not await P("player.video.paused"))
    ok("kein Tempo am LG",not await p.locator(".tvb [data-b=speed]").is_visible())
    for _ in range(9):
        if await F()=="more": break
        await k("ArrowRight")
    await k("Enter"); await p.wait_for_timeout(200); ok("Menü auf",await P("player.menuOpen")); await k("Escape"); ok("Menü zu, Fokus zurück",await F()=="more" and not await P("player.menuOpen"),await F())
    await P("(player.__n=player.native,player.__t=player.tracks,player.native=false,player.tracks=()=>[{}],player.hasPrev=true,player.setIcons())"); w=await p.evaluate("(()=>{const b=document.querySelector('.tvb');return [b.scrollWidth,b.clientWidth,[...b.querySelectorAll('button')].filter(x=>x.offsetParent).length]})()"); ok("alle Knöpfe passen",w[0]<=w[1],w); await S("all"); await P("(player.native=player.__n,delete player.tracks,player.hasPrev=false,player.setIcons())")
    await k("ArrowDown"); await p.wait_for_timeout(500); ok("runter: Details",await p.locator("#tvd").count()==1); ok("Video läuft weiter",not await P("player.video.paused")); ok("Fokus Info",await F()=="info",await F()); await S("info")
    await k("ArrowDown"); y=[]
    if "txt-more" in await p.evaluate("document.activeElement.className"): await k("Enter")
    for _ in range(4): await k("ArrowDown"); y.append(await p.evaluate("document.querySelector('.tvd-p:not([hidden])').scrollTop"))
    ok("Text scrollt",y[-1]>0,y)
    await p.keyboard.down("ArrowUp")
    for _ in range(12): await p.keyboard.down("ArrowUp"); await p.wait_for_timeout(60)
    await p.keyboard.up("ArrowUp"); ok("gehalten: Details bleiben offen",await p.locator("#tvd").count()==1)
    ok("zurück zum Reiter",await F()=="info",await F())
    await k("ArrowRight"); await p.wait_for_timeout(900); ok("Kommentare da",await p.locator("#tvd .cm").count()==20,await p.locator("#tvd .cm").count()); await k("ArrowDown"); await S("comments")
    await k("Enter"); await p.wait_for_timeout(500); ok("Antworten auf",await p.locator("#tvd .replies .cm").count()==3,await p.locator("#tvd .replies .cm").count()); await k("ArrowDown"); ok("Fokus Antwort","reply" in await F()); await S("replies"); await k("ArrowUp","Enter")
    await k("ArrowDown"); h=await p.evaluate("document.activeElement.offsetHeight"); await k("Enter"); h2=await p.evaluate("document.activeElement.offsetHeight"); ok("langer Kommentar aufgeklappt",h2>h,(h,h2))
    for _ in range(26): await k("ArrowDown")
    await p.wait_for_timeout(800); n=await p.locator("#tvd .cm").count(); ok("weitere Kommentare geladen",n>25,n)
    await k("ArrowLeft"); print("  links:",await F())
    seq=[]
    for _ in range(5): seq.append(await F()); await k("ArrowLeft")
    seq.append(await F()); print("  Reihe links",seq)
    await k("ArrowUp"); ok("hoch: Kanal",await p.evaluate("document.activeElement.matches('.ch')")); await k("ArrowDown"); ok("Abo-Knopf",await F()=="sub",await F()); await S("left"); await k("Enter"); await p.wait_for_timeout(600); print("  Abo:",await p.locator("#tvd .subbtn").inner_text(),await F(),await p.evaluate("document.querySelector(\"#popup\").className+document.querySelector(\"#popup\").innerText")); await S("sub")
    await k("Escape"); ok("Rückfrage zu, Details offen",await p.locator("#popup.show").count()==0 and await p.locator("#tvd").count()==1); print("  Fokus danach",await F())
    await k("ArrowRight","Enter"); await p.wait_for_timeout(300); ok("Mag ich",await p.locator("#tvd [data-vote=likes].on").count()==1)
    await k("ArrowRight","ArrowRight","Enter"); await p.wait_for_timeout(500); ok("Speichern-Dialog",await p.locator("#modal.show").count()==1); await S("save"); await k("Escape"); ok("nur Dialog zu",await p.locator("#modal.show").count()==0 and await p.locator("#tvd").count()==1)
    await k("ArrowRight"); await k("ArrowUp") if False else None
    print("  nach Dialog:",await F())
    await p.focus("#tvd [data-tab=chapters]"); await k("Enter"); await p.wait_for_timeout(250); await k("ArrowDown","ArrowDown"); await S("chapters"); await k("Enter"); await p.wait_for_timeout(300); ok("Kapitel springt",abs(await P("player.video.currentTime")-130)<4,await P("player.video.currentTime"))
    await p.focus("#tvd [data-tab=related]"); await k("Enter"); await p.wait_for_timeout(250); await k("ArrowDown","ArrowDown"); await p.wait_for_timeout(300); await S("related")
    await k("Escape"); await p.wait_for_timeout(300); ok("Zurück: Video groß",await p.locator("#tvd").count()==0 and await P("player.root.offsetWidth")==1920); ok("noch auf Videoseite","/watch" in p.url)
    await k("ArrowDown","ArrowDown"); await p.wait_for_timeout(300); await p.focus("#tvd [data-tab=related]"); await k("Enter"); await p.wait_for_timeout(250); await k("ArrowDown","Enter"); await p.wait_for_timeout(3000)
    ok("ähnliches Video",("vid00000003" not in p.url) and "/watch" in p.url and await p.locator("#tvd").count()==0,p.url); ok("spielt groß",await P("player.root.offsetWidth")==1920)
    await k("Escape"); await p.wait_for_timeout(2500); print("  zurück:",p.url); await k("Escape"); await p.wait_for_timeout(1500); ok("zurück zur Liste",p.url.rstrip("/")==O,p.url)
    # PC
    c=await ctx(b,1440,900); p=await pg(c); await p.goto(O+"/"); await login(p,"mija"); await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(1500); await p.click(".card[data-vid=vid00000003] .th"); await p.wait_for_timeout(3000); ok("PC: alte Leiste",await p.locator(".ytp-bar .b-play").is_visible() and await p.locator(".tvb").count()==0); await p.screenshot(path=SHOT+"p_pc.png")
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
