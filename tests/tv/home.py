"""TV: the rail, the lists, search and where the focus is after a page change. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija"); await p.wait_for_timeout(1500)
    K=p.keyboard.press
    async def k(*a):
        for x in a: await K(x); await p.wait_for_timeout(110)
    F=lambda:p.evaluate("(()=>{const a=document.activeElement;return a.closest('.card')?.dataset.vid||(a.closest('#mguide')?'rail:'+a.innerText.trim():'')||(a.matches('.chip')?'chip:'+a.innerText:'')||a.id||a.className||a.tagName})()")
    S=lambda n:p.screenshot(path=SHOT+f"h{n}.png"); op=lambda:p.evaluate("document.body.classList.contains('railopen')")
    ok("Start: Fokus auf Video",(await F()).startswith("vid"),await F()); f0=await F(); await S("home")
    ok("Kopfzeile weg",not await p.locator("#mast").is_visible()); ok("3 pro Reihe",await p.evaluate("getComputedStyle(document.querySelector('#page .vgrid')).gridTemplateColumns.split(' ').length")==3)
    await k("ArrowRight","ArrowRight"); f=await F(); await k("ArrowRight"); ok("rechts endet in der Reihe",await F()==f); await k("ArrowDown"); f=await F(); await k("ArrowLeft","ArrowLeft"); 
    await k("ArrowLeft"); ok("links: Leiste offen",(await F()).startswith("rail:") and await op(),await F()); await S("rail"); seq=[]
    for _ in range(9): seq.append(await F()); await k("ArrowDown")
    print("  Leiste:",seq); 
    await k("ArrowRight"); ok("rechts zurueck an dieselbe Stelle",(await F()).startswith("vid") and not await op(),await F())
    for _ in range(5): await k("ArrowUp")
    ok("hoch zu den Filtern",(await F()).startswith("chip"),await F()); 
    for _ in range(6):
        if (await F()).startswith("rail"): break
        await k("ArrowLeft")
    ok("Filter links: Leiste",(await F()).startswith("rail"),await F())
    for _ in range(9): await k("ArrowUp")
    ok("ganz oben Suche","Suchen" in await F(),await F()); await k("Enter"); await p.wait_for_timeout(200); ok("Suche offen",await F()=="q"); await p.keyboard.type("nacht"); await p.wait_for_timeout(400); await S("search")
    await k("Escape"); ok("Zurueck: Leiste",(await F()).startswith("rail") and not await p.locator("#mast").is_visible(),await F()); await k("Enter"); await p.evaluate("document.querySelector('#q').value=''"); await p.keyboard.type("nachtzug"); await K("Enter"); await p.wait_for_timeout(1200); ok("Suche fuehrt zu Ergebnissen","/results" in p.url and not await p.locator("#mast").is_visible(),p.url); await S("results")
    await k("Escape"); await p.wait_for_timeout(1200); ok("Zurueck zum Start",p.url.rstrip("/")==O,p.url)
    print("  Fokus:",await F()); await k("ArrowDown","ArrowDown","ArrowRight"); f=await F(); y=await p.evaluate("scrollY"); await K("Enter"); await p.wait_for_timeout(2500); ok("Video auf","/watch" in p.url,p.url); await k("Escape"); await p.wait_for_timeout(1800); ok("Zurueck: selbes Video gewaehlt",await F()==f,(f,await F()))
    for r,n in (("/feed/subscriptions","subs"),("/feed/you","you"),("/settings","set"),("/feed/music","music"),("/feed/history","hist"),("/feed/channels","chan"),("/shorts","shorts")):
        await p.goto(O+r); await p.wait_for_timeout(2300); print("  ",r,await F()); await S(n)
    await p.goto(O+"/"); await p.wait_for_timeout(1800); await k("ArrowLeft"); 
    for _ in range(9): await k("ArrowDown")
    ok("unten Konto","mija" in await F(),await F()); await k("Enter"); await p.wait_for_timeout(300); ok("Konto: Auswahl",await p.locator("#who").count()==1); await k("Escape"); ok("zurueck in Leiste",(await F()).startswith("rail"))
    await k("ArrowUp"); await k("Enter"); await p.wait_for_timeout(1500); ok("Einstellungen","/settings" in p.url and not (await F()).startswith("rail"),(p.url,await F()))
    c=await ctx(b,1440,900); p=await pg(c); await p.goto(O+"/"); await login(p,"mija"); await p.wait_for_timeout(1000); ok("PC: Kopfzeile, keine TV-Leiste",await p.locator("#mast").is_visible() and await p.locator("#mguide .ri").count()==0); await p.screenshot(path=SHOT+"p_hpc.png")
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
