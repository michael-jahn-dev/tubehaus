"""TV: spacing and sizes that were wrong once. Started by run.py."""
from common import *
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=CHROME,args=["--no-sandbox"])
    c=await ctx(b,1920,1080,TV); p=await pg(c); await p.goto(O+"/"); await p.wait_for_timeout(1200); await login(p,"mija")
    async def k(*a):
        for x in a: await p.keyboard.press(x); await p.wait_for_timeout(130)
    F=lambda:p.evaluate("(()=>{const a=document.activeElement;return (a.closest('#mguide')?'rail:':'')+(a.innerText||a.name||a.className||a.tagName).trim().slice(0,30)})()")
    S=lambda n:p.screenshot(path=SHOT+f"k{n}.png")
    await p.goto(O+"/settings"); await p.wait_for_timeout(2000); await k("ArrowLeft"); ok("Auswahlfeld links: Leiste",(await F()).startswith("rail"),await F()); await k("ArrowRight","ArrowDown"); await S("set1")
    n=0
    while not (await F()).startswith("rail") and n<8: await k("ArrowLeft"); n+=1
    ok("Design links: Leiste",(await F()).startswith("rail"),(n,await F())); await k("ArrowRight","ArrowDown","ArrowDown","ArrowDown"); await S("set2"); await k("ArrowLeft"); ok("Schalter links: Leiste",(await F()).startswith("rail"),await F())
    await p.goto(O+"/feed/you"); await p.wait_for_timeout(2300); await S("you0"); await k("ArrowDown"); await p.wait_for_timeout(400)
    for _ in range(6): await k("ArrowLeft")
    if (await F()).startswith("rail"): await k("ArrowRight")
    await p.wait_for_timeout(500); await S("you1"); print("  Reihe:",await p.evaluate("(()=>{const h=document.querySelector('.hrow'),a=document.activeElement,r=a.getBoundingClientRect(),q=h.getBoundingClientRect();return [h.scrollLeft,r.left-q.left,q.top-r.top]})()"))
    await p.goto(O+"/feed/subscriptions"); await p.wait_for_timeout(2000); await k("ArrowUp"); await p.wait_for_timeout(300); await S("subs"); print("  oben:",await F())
    await p.evaluate("(()=>{const d=document.querySelectorAll('#page .dur');d[1].className='dur live';d[1].innerHTML=d[1].innerHTML='<svg class=ic viewBox=\"0 0 24 24\"><circle cx=12 cy=12 r=6 /></svg>LIVE'})()"); await p.screenshot(path=SHOT+"dur.png",clip={"x":480,"y":560,"width":900,"height":140})
    await b.close()
  print("FEHLER:",bad)
asyncio.run(main())
raise SystemExit(bool(bad))
