"""TV: what the ordinary watch page and header have is there with a remote too, and the end of a video. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    c=await ctx(b,1920,1080,TV); p=await pg(c)
    async def seg(r): await r.fulfill(json=[{"videoID":"vid00000006","segments":[{"category":"intro","actionType":"skip","segment":[3,60],"UUID":"a","videoDuration":594}]}],headers={"Access-Control-Allow-Origin":"*"})
    async def dis(r): await r.fulfill(json={"likes":1904,"dislikes":37},headers={"Access-Control-Allow-Origin":"*"})
    await c.route("**/api/skipSegments/*",seg); await c.route("**/votes?*",dis)
    await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija"); await p.wait_for_timeout(1500)
    async def k(*a,w=140):
        for x in a: await p.keyboard.press(x); await p.wait_for_timeout(w)
    F=lambda:p.evaluate("(()=>{const a=document.activeElement;return (a.closest('#mguide')?'rail:':'')+(a.closest('[data-vid]')?.dataset.vid||'')+'|'+(a.innerText||a.placeholder||a.id||'').trim().slice(0,40).replace(/\\n/g,' ')+'|'+a.className})()")
    S=lambda n:p.screenshot(path=SHOT+f"x{n}.png")
    P=lambda x:p.evaluate(f"(async()=>{{const {{player}}=await import('/y/core.js');return {x}}})()")
    SET=lambda k,v:p.evaluate("(async([k,v])=>{(await import('/y/util.js')).settings[k]=v})",[k,v])
    tabs=lambda:p.evaluate("[...document.querySelectorAll('.tvd-tabs button')].map(b=>b.innerText)")
    async def oben():
        for _ in range(60):
            if await p.evaluate("!!document.activeElement.closest('.tvd-tabs')"): return
            await k("ArrowUp",w=40)
    async def tab(n):
        await oben()
        for _ in range(12):
            T=await tabs(); i=T.index(n) if n in T else -1; j=await p.evaluate("[...document.querySelectorAll('.tvd-tabs button')].indexOf(document.activeElement)")
            if i<0 or j<0: return False
            if i==j: return True
            await k("ArrowRight" if j<i else "ArrowLeft",w=230)
        return False
    # Skip-Knopf
    await p.goto(O+"/watch?v=vid00000006"); await p.wait_for_timeout(3500); await P("player.seek(10)"); await p.wait_for_timeout(700); await p.evaluate("document.querySelector('.ytp').classList.remove('ctl')"); await S("skip")
    ok("Skip-Knopf zu sehen",await p.locator(".ytp-skipbtn.show").is_visible()); await k("Enter",w=500); t=await P("player.video.currentTime"); ok("OK ueberspringt",59<t<64,t)
    # Kapitelname
    await k("ArrowDown"); await p.wait_for_timeout(400); t=await p.locator(".tvb-tm .ytp-chap").inner_text(); ok("Kapitel in der Leiste","Abfahrt" in t or len(t)>2,t); r=await p.evaluate("(()=>{const h=document.querySelector('.tvb-h'),[a,b]=[...h.children].map(x=>x.getBoundingClientRect());return [a.left-b.left,b.top-a.bottom]})()"); ok("Kanal steht unter dem Titel",abs(r[0])<1 and r[1]>=0,r); await S("bar")
    # Details
    await k("ArrowDown",w=900); await p.wait_for_timeout(1200); T=await tabs(); print("  Tabs",T); ok("alle Reiter",all(x in T for x in ("Chat-Wiedergabe","Kommentare","Kapitel","Transkript")),T)
    await p.evaluate("(()=>{document.querySelector('#tvd .w-ch b').firstChild.textContent='HSU - Harder Styles United Official Channel';document.querySelector('#tvd h1').textContent='Ein sehr langer Titel, der ganz sicher zwei Zeilen braucht, weil er alles schon im Titel verraten will'})()"); r=await p.evaluate("(()=>{const b=document.querySelector('#tvd .w-ch b'),x=document.querySelector('.tvd-b').getBoundingClientRect(),l=[...document.querySelectorAll('.tvd-b > *')].pop().getBoundingClientRect();return [b.scrollWidth-b.clientWidth,innerHeight-x.bottom,1186-l.right]})()"); ok("langer Kanalname ganz zu sehen, Knoepfe passen",r[0]<=0 and r[1]>20 and r[2]>=-1,r); await S("lang"); ok("Zahl der Dislikes",await p.locator("#tvd .dc").inner_text()=="37"); ok("Haken am Kanal",await p.locator("#tvd .w-ch .vf").count()==1); ok("Hashtags",await p.locator("#tvd .tg").count()==2); await S("info")
    await k("ArrowDown"); ok("runter: Hashtag","tg" in await F(),await F()); await k("ArrowRight"); ok("rechts: zweiter Hashtag","Norwegen" in await F(),await F()); await k("ArrowDown"); ok("runter: Mehr","txt-more" in await F(),await F()); await S("clamp")
    await k("Enter",w=300); await k("ArrowDown"); ok("Zeitlink im Text erreichbar","2:10" in await F(),await F()); await k("Enter",w=400); t=await P("player.video.currentTime"); ok("Zeitlink springt",129<t<135,t)
    seen=[]
    for _ in range(30): await k("ArrowDown",w=60); seen.append(await F())
    ok("Kanallink im Text erreichbar",any("Bergzeit" in x for x in seen)); ok("Auf einen Blick erreichbar",any("gl-" in x or "chip" in x for x in seen),seen[-6:]); await S("glance"); await p.evaluate("document.querySelector('#tvd .gl-h').focus()"); await k("Enter",w=300); ok("Mehr: Neues gewaehlt und zu sehen","gl-it" in await F() and await p.evaluate("(()=>{const r=document.activeElement.getBoundingClientRect();return r.top>90&&r.bottom<1040})()"),await F()); await S("glmore"); await p.evaluate("document.querySelector('#tvd .gl-kw button').focus()"); await k("Enter",w=300); ok("Stichwort: Treffer gewaehlt und zu sehen",await p.evaluate("(()=>{const a=document.activeElement,r=a.getBoundingClientRect();return !!a.closest('.gl-hits')&&r.top>90&&r.bottom<1040})()"),await F()); await S("glkw"); t=await P("player.video.currentTime"); await k("ArrowDown","Enter",w=400); ok("Treffer springt",abs(await P("player.video.currentTime")-t)>3); await oben(); ok("hoch bis zu den Reitern",await p.evaluate("!!document.activeElement.closest('.tvd-tabs')"),await F())
    ok("Transkript",await tab("Transkript")); await p.wait_for_timeout(600); await k("ArrowDown"); await S("words"); n=await p.locator("#tvd .tr-it").count(); ok("Zeilen",n==64,n); await oben(); await k("ArrowDown"); 
    for _ in range(40):
        if "tr-pick" in await F(): break
        await k("ArrowUp",w=40)
    ok("Sprachwahl erreichbar","tr-pick" in await F(),await F()); await k("Enter","ArrowDown","Enter",w=400); await p.wait_for_timeout(500); ok("andere Sprache","Line 0" in await p.locator("#tvd .tr-it").first.inner_text())
    ok("Chat",await tab("Chat-Wiedergabe")); await p.wait_for_timeout(1500); n=await p.locator("#tvd .chat-line").count(); ok("Chatzeilen",n>5,n); await S("chat")
    ok("Kommentare",await tab("Kommentare")); await p.wait_for_timeout(700); await k("ArrowDown"); ok("erster Kommentar","cm" in await F(),await F()); await k("ArrowRight"); ok("rechts: Name","Lena" in await F(),await F()); await k("ArrowLeft"); await k("ArrowUp"); ok("hoch: Sortieren","sortb" in await F(),await F()); await k("Enter",w=300); ok("Sortiermenue",await p.locator("#popup.show .mi").count()==2); await k("Escape"); await S("comments"); await oben()
    ok("Aehnliche",await tab("Ähnliche Videos")); await p.wait_for_timeout(500); await k("ArrowDown"); 
    for _ in range(25): await k("ArrowDown",w=60)
    ok("Aehnliche laden nach",await p.locator("#tvd [data-vid^=more]").count()==8)
    # zurueck zum grossen Bild: hoch, und Klick auf das Video
    await oben(); await k("ArrowUp",w=400); ok("hoch: Video gross",await p.locator("#tvd").count()==0 and await P("player.root.offsetWidth")==1920 and not await P("player.video.paused")); await k("ArrowDown","ArrowDown",w=600); ok("wieder offen",await p.locator("#tvd").count()==1); await p.mouse.click(600,350); await p.wait_for_timeout(400); ok("Klick aufs Video: gross, laeuft weiter",await p.locator("#tvd").count()==0 and not await P("player.video.paused")); await k("ArrowDown","ArrowDown",w=700)
    if not await p.locator("#tvd").count(): await k("ArrowDown",w=700)
    # Mehr
    await p.evaluate("document.querySelector('#tvd [data-more]').focus()"); await k("Enter",w=300); t=await p.locator("#popup").inner_text(); ok("Mehr-Menue",all(x in t for x in ("Warteschlange","gesehen","Gemeinsam")),t); await S("more"); await k("ArrowDown","Enter",w=500); ok("als gesehen markiert","Gesehen" in await p.locator("#tvd .m").inner_text(),await p.locator("#tvd .m").inner_text())
    # Gemeinsam
    await p.evaluate("document.querySelector('#tvd [data-more]').focus()"); await k("Enter",w=300); await k("ArrowDown","ArrowDown","Enter",w=400); t=await p.locator("#popup").inner_text(); ok("Raum anlegen oder beitreten","Code" in t or "Raum" in t,t); await k("Enter",w=1200); T=await tabs(); ok("Reiter Gemeinsam","Gemeinsam ansehen" in T,T); ok("Raum zu sehen",await p.locator("#tvd #party").is_visible()); await S("party"); await k("ArrowDown"); ok("Raum erreichbar",await p.evaluate("!!document.activeElement.closest('#party')"),await F())
    await p.evaluate("document.querySelector('#party .py-x').click()"); await p.wait_for_timeout(500); ok("Raum verlassen",await p.locator("#party").count()==0 and "Gemeinsam ansehen" not in await tabs()); await k("Escape","Escape")
    # Playlist-Reiter
    await p.goto(O+"/watch?v=vid00000003&list=WL&index=4"); await p.wait_for_timeout(3500); await k("ArrowDown","ArrowDown",w=500); ok("Reiter Playlist",await tab("Playlist")); await p.wait_for_timeout(300); await k("ArrowDown"); ok("laufendes Video gewaehlt","cur" in await F(),await F()); await S("list"); 
    for _ in range(9):
        if "lp" in (await F()).split("|")[-1] or "sf" in (await F()).split("|")[-1]: break
        await k("ArrowUp",w=60)
    await p.evaluate("document.querySelector('#tvd .lp').focus()"); await k("Enter"); ok("Playlist wiederholen",await p.evaluate("sessionStorage.getItem('yt.plloop')")=="WL"); await k("ArrowRight"); ok("daneben Zufall","sf" in await F(),await F()); await p.evaluate("sessionStorage.removeItem('yt.plloop')"); await k("Escape")
    # aus der Liste entfernen: keine leere Zeile, Nummern und Anzahl stimmen
    async def weg(r): await r.fulfill(json={"ok":True})
    await c.route("**/api/p/yt/list",weg); await p.goto(O+"/playlist?list=WL"); await p.wait_for_timeout(2500)
    async def raus(n):
        await p.evaluate(f"document.querySelectorAll('.plrow .th')[{n}].focus()"); await p.keyboard.down("Enter"); await p.wait_for_timeout(700); await p.keyboard.up("Enter"); await p.wait_for_timeout(300)
        await p.evaluate("document.querySelector('#popup [data-a=unpl]').focus()"); await k("Enter",w=700)
    Q=lambda:p.evaluate("[...document.querySelectorAll('.plrow')].map(r=>[r.querySelector('.idx').innerText,r.dataset.vid,new URL(r.querySelector('.th')?.href||'http://x').searchParams.get('index')])")
    v0=await Q(); await raus(0); v1=await Q(); ok("erste weg, keine leere Zeile",len(v1)==len(v0)-1 and [x[1] for x in v1]==[x[1] for x in v0[1:]],v1); ok("neu nummeriert",[x[0] for x in v1]==[str(j+1) for j in range(len(v1))]==[x[2] for x in v1],v1); ok("Auswahl auf der naechsten",(await F()).startswith(v0[1][1]),await F())
    h=await p.evaluate("[document.querySelector('.pl-hero .s').innerText,document.querySelector('.pl-btns a').href,document.querySelector('.pl-cover img').src]"); ok("Anzahl und Alle abspielen",str(len(v1)) in h[0] and v1[0][1] in h[1] and v1[0][1] in h[2],h); await S("unlisted")
    await raus(len(v1)-1); v2=await Q(); ok("letzte weg",len(v2)==len(v1)-1 and (await F()).startswith(v2[-1][1]),await F()); await c.unroute("**/api/p/yt/list")
    # Ende: Empfehlungen
    async def ende(u):
        await p.goto(O+u); await p.wait_for_timeout(3800); await P("player.play()"); await P("player.video.currentTime=player.video.duration-1.2"); await p.wait_for_timeout(2600)
    await ende("/watch?v=vid00000003"); await S("end"); ok("Ende mit Countdown und vier Empfehlungen",await p.locator(".ytp-end.show .go").count()==1 and await p.locator(".ytp-end .card").count()==4); await k("ArrowDown"); ok("runter: Empfehlung",(await F()).startswith("vid"),await F()); await k("ArrowUp"); ok("hoch: Knoepfe","go" in await F() or "cancel" in await F(),await F())
    await k("Tab") if False else await p.evaluate("document.querySelector('.ytp-end .cancel').focus()"); await k("Enter",w=400); ok("Abbrechen: nur noch Empfehlungen",await p.locator(".ytp-end.show .cnt").count()==0 and await p.locator(".ytp-end.show .card").count()==8); await p.wait_for_timeout(8500); ok("kein Weiterspringen","vid00000003" in p.url); await S("recs")
    # Zurueck am Ende: die Seite vor dem Video, auch nach mehreren Videos hintereinander
    G=lambda h:p.evaluate(f"import('/y/core.js').then(m=>m.navigate('{h}'))")
    async def fertig(): await P("player.play()"); await P("player.video.currentTime=player.video.duration-1.2"); await p.wait_for_timeout(2600)
    await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(1500); await G("/watch?v=vid00000003"); await p.wait_for_timeout(3500); await fertig(); await k("Escape",w=1500); ok("Zurueck beim Countdown: Seite davor","/feed/subscriptions" in p.url and await p.locator("#mini.show").count()==0,p.url); await p.wait_for_timeout(8000); ok("und bleibt da","/feed/subscriptions" in p.url,p.url)
    await G("/watch?v=vid00000003"); await p.wait_for_timeout(3500); await fertig(); await k("Enter",w=3500); u1=p.url; await fertig(); await k("ArrowDown","Enter",w=3500); u2=p.url; ok("zwei weitere Videos","watch" in u1 and "watch" in u2 and u1!=u2,(u1,u2)); await fertig(); await k("Escape",w=1500); ok("Zurueck: trotzdem die Seite davor","/feed/subscriptions" in p.url,p.url)
    await SET("autoplay",False); await ende("/watch?v=vid00000003"); ok("Autoplay aus: Empfehlungen",await p.locator(".ytp-end.show .card").count()==8,await F()); f=(await F()).split("|")[0]; await k("ArrowRight"); g=(await F()).split("|")[0]; ok("rechts: naechste",g!=f and g.startswith("vid"),(f,g)); await k("ArrowDown"); await k("Enter",w=2500); ok("Empfehlung startet","vid00000003" not in p.url and await p.locator(".ytp-end.show").count()==0,p.url)
    await ende("/watch?v=vid00000003&list=WL&index=4"); ok("Playlist, Autoplay aus: Empfehlungen",await p.locator(".ytp-end.show .card").count()==8); await k("ArrowUp"); ok("hoch: Erneut ansehen","again" in await F(),await F()); await k("Enter",w=1200); ok("spielt von vorn",await P("player.video.currentTime")<5 and await p.locator(".ytp-end.show").count()==0); await SET("autoplay",True)
    # Leiste links
    await p.goto(O+"/"); await p.wait_for_timeout(2500); await k("ArrowLeft"); seq=[]
    for _ in range(12): await k("ArrowDown",w=60); seq.append((await F()).split("|")[1])
    print("  Leiste",seq); ok("Trends, Benachrichtigungen, Inkognito",all(any(x in y for y in seq) for x in ("Trends","Benachrichtigungen","Inkognito"))); await S("rail")
    await p.evaluate("document.querySelector('#mguide .bell').focus()"); await k("Enter",w=700); ok("Mitteilungen offen, erste gewaehlt","bl-it" in (await F()).split("|")[-1],await F()); await S("bell"); r=await p.evaluate("(()=>{const r=document.querySelector('.dlg.bell').getBoundingClientRect();return [r.left-(innerWidth-r.right),r.top-(innerHeight-r.bottom)]})()"); ok("in der Mitte",abs(r[0])<3 and abs(r[1])<3,r)
    B=lambda:p.evaluate("document.querySelector('#mguide .bell i').textContent"); ok("Ansehen allein markiert nichts",await B()!="",await B())
    for _ in range(9): await k("ArrowDown",w=80)
    ok("Gewaehltes ganz zu sehen",await p.evaluate("(()=>{const a=document.activeElement.getBoundingClientRect(),b=document.querySelector('.bl').getBoundingClientRect();return a.top>=b.top-1&&a.bottom<=b.bottom+1})()"),await F()); await S("bell2")
    for _ in range(12):
        if "bl-it" not in await F(): break
        await k("ArrowUp",w=60)
    ok("hoch: Knoepfe","allread" in await F() or (await F()).split("|")[-1]=="x",await F()); await p.evaluate("document.querySelector('.allread').focus()"); await k("Enter",w=700); ok("alle gelesen",await p.locator(".bl .new").count()==0 and await B()=="",await B()); await k("Escape"); ok("zu, zurueck zur Glocke",await p.locator("#modal.show").count()==0 and "bell" in await F(),await F())
    # Zeiger: gehalten oeffnet das Menue, kurz geklickt das Video
    async def halten(x,y,ms,dx=0):
        await p.mouse.move(x,y); await p.mouse.down(); await p.wait_for_timeout(ms//2); await p.mouse.move(x+dx,y+4); await p.wait_for_timeout(ms//2); await p.mouse.up(); await p.wait_for_timeout(500)
    await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(2500); r=await p.evaluate("(()=>{const r=document.querySelectorAll('#page .card[data-vid] .th')[1].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    await halten(*r,900,dx=12); ok("Zeiger gehalten: Menue, kein Video",await p.locator("#popup.show .mi").count()>2 and "/feed/subscriptions" in p.url,p.url); await S("hold"); await p.locator('#popup [data-a="queue"]').click(); await p.wait_for_timeout(400); ok("Eintrag anklickbar",await p.locator("#popup.show").count()==0 and "/feed/subscriptions" in p.url)
    await halten(*r,500,dx=200); await p.wait_for_timeout(500); ok("weggezogen: kein Menue",await p.locator("#popup.show").count()==0); 
    if "/feed/subscriptions" not in p.url: await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(2500)
    await halten(*r,900); await p.keyboard.press("Escape"); await p.wait_for_timeout(300); await p.mouse.click(*r); await p.wait_for_timeout(1500); ok("kurzer Klick danach: Video","/watch" in p.url,p.url)
    # Trends wie die anderen Listen
    await p.goto(O+"/feed/trending"); await p.wait_for_timeout(2500); await S("trends"); r=await p.evaluate("[...document.querySelectorAll('.rank .th')].slice(0,3).map(x=>Math.round(x.getBoundingClientRect().top))"); ok("Trends: drei in einer Reihe",len(r)==3 and max(r)-min(r)<9,r)
    # Suche: Begriff aendern, Filter
    await p.goto(O+"/results?search_query=nachtzgu"); await p.wait_for_timeout(2500); await S("search"); print("  Suche",await F()); ok("Suchbegriff steht da",await p.locator(".sp-q").inner_text()=="nachtzgu"); await k("ArrowUp","ArrowUp","ArrowUp"); await p.evaluate("document.querySelector('.sp-q').focus()"); await k("ArrowRight"); ok("daneben Filter","filt" in await F(),await F()); await k("ArrowLeft"); ok("zurueck zum Begriff","sp-q" in await F(),await F()); await k("Enter",w=500); ok("Begriff im Feld",await p.input_value("#q")=="nachtzgu"); await S("edit"); await k("Escape"); ok("Zurueck: wieder am Begriff","sp-q" in await F(),await F())
    await k("Enter","Backspace","Backspace",w=200); await p.keyboard.type("ug"); await k("Enter",w=2500); ok("korrigiert gesucht","search_query=nachtzug" in p.url and await p.locator(".sp-q").inner_text()=="nachtzug",p.url)
    await p.evaluate("document.querySelector('.filt').focus()"); await k("Enter",w=400); await S("filter"); ok("Filter offen","chip on" in await F(),await F()); await k("ArrowRight","ArrowRight","ArrowRight","Enter"); Z=[]
    for _ in range(3): await k("ArrowDown"); Z.append(await p.evaluate("document.activeElement.dataset.k"))
    ok("runter: keine Zeile ausgelassen",Z==["date","type","duration"],Z); await k("ArrowRight","Enter"); await S("filter2"); n=await p.locator(".tf .chip.on").count(); u=p.url
    for _ in range(9): await k("ArrowDown",w=60)
    ok("runter: Anwenden erreichbar",(await F()).split("|")[1] in ("Anwenden","Zurücksetzen"),await F()); ok("bis dahin nichts geladen",p.url==u); await p.evaluate("document.querySelector('.tf-b .go').focus()"); await k("Enter",w=2500); ok("Filter angewandt","date=" in p.url and "duration=" in p.url and "filters=" not in p.url,p.url); ok("Anzahl am Knopf","(2)" in await p.locator(".filt").inner_text()); await p.evaluate("document.querySelector('.filt').focus()"); await k("Enter",w=400); await p.evaluate("document.querySelector('.tf-b .reset').focus()"); await k("Enter"); await k("ArrowLeft","Enter",w=2000); ok("zurueckgesetzt","date=" not in p.url,p.url)
    await p.goto(O+"/"); await p.wait_for_timeout(2000)
    await p.evaluate("document.querySelector('#mguide .inc').focus()"); await k("Enter"); ok("Inkognito an",await p.evaluate("sessionStorage.getItem('yt.incognito')")=="1"); await S("inc"); await k("Enter"); ok("Inkognito aus",await p.evaluate("sessionStorage.getItem('yt.incognito')") is None)
    # Suchverlauf loeschen
    await p.evaluate("localStorage.setItem('yt.sh',JSON.stringify(['eins','zwei']))"); await p.evaluate("document.querySelector('#mguide .ri').click()"); await p.wait_for_timeout(300); await k("ArrowDown","ArrowRight"); await S("sugg"); await k("Enter"); t=await p.evaluate("localStorage.getItem('yt.sh')"); ok("ein Suchbegriff geloescht",json.loads(t)==["zwei"] and "/results" not in p.url,t); await k("Escape")
    # Name einer neuen Playlist ohne prompt()
    await p.goto(O+"/feed/playlists"); await p.wait_for_timeout(1500); await p.evaluate("document.querySelector('.newpl').focus()"); await k("Enter",w=400); ok("Eingabefeld statt prompt",await p.locator(".asktext input").count()==1); await S("ask"); await k("Escape"); ok("abgebrochen",await p.locator("#modal.show").count()==0)
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
