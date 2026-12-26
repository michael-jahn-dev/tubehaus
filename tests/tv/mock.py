"""In front of a real TubeHaus server (accounts, settings, library): the web files and an invented YouTube."""
import time,sys,re,json,os,mimetypes,http.client,urllib.parse
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../web"); MEDIA=os.environ["TV_MEDIA"]+"/"
CH=[("Werkbank Nord","#0f766e"),("Bergzeit","#1d4ed8"),("Küchenlabor","#b45309"),("Nachtzug","#6d28d9"),("Pixelgarten","#15803d"),("Kabelsalat","#be123c")]
T=["Alte Bandsäge komplett restauriert","Drei Tage auf dem Höhenweg","Sauerteig ohne Waage","Mit dem Nachtzug nach Norden","Ein Garten aus Pixeln","Heimserver leise bekommen","Regal ohne sichtbare Schrauben","Wintertour bei minus 15 Grad","Brühe, die wirklich klar wird","Der längste Bahnsteig","Kleine Spiele, große Ideen","Netzwerk einfach erklärt","Hobel richtig einstellen","Hüttenabend im Schnee","Nudeln von Hand","Unterwegs im Speisewagen"]
now=int(time.time())
feed=[{"id":"vid%08d"%i,"title":t,"author":CH[i%6][0],"authorId":"UC%022d"%(i%6),"published":now-3600*(3+i*7),"len":300+i*97,"views":1200*(i+3)**2} for i,t in enumerate(T)]
lib={"subs":{"UC%022d"%i:{"name":c,"thumb":"/av/%d.svg"%i} for i,(c,_) in enumerate(CH)},"wl":[],"likes":[],"dislikes":[],"playlists":{},"groups":[]}
def thumb(i,big=True):
    c=CH[i%6][1]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{c}"/><stop offset="1" stop-color="#0b1220"/></linearGradient></defs><rect width="640" height="360" fill="url(#g)"/><circle cx="{120+i*37%400}" cy="{110+i*53%140}" r="{60+i*7%50}" fill="#fff" opacity=".13"/><path d="M0 {250+i*9%50} Q 200 {180+i*17%90} 640 {260-i*11%60} V360 H0z" fill="#000" opacity=".28"/></svg>'

LOG=[]
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def out(self,b,ct,st=200,hd=()):
        if isinstance(b,str): b=b.encode()
        self.send_response(st); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(b)))
        for k,v in hd: self.send_header(k,v)
        self.end_headers(); self.wfile.write(b)
    def up(self,m,path,body=None):
        c=http.client.HTTPConnection("127.0.0.1",3010,timeout=20)
        c.request(m,path,body,{k:v for k,v in self.headers.items() if k.lower() not in("host","connection")})
        r=c.getresponse(); return r.status,r.read(),r.getheaders()
    def go(self):
        u=urllib.parse.urlparse(self.path); p=u.path
        n=int(self.headers.get("Content-Length") or 0); body=self.rfile.read(n) if n else None
        if p=="/__log": return self.out(json.dumps(LOG),"application/json")
        if p.startswith("/y/"):
            f=W+p
            return self.out(open(f,"rb").read(),"text/javascript" if p.endswith(".js") else mimetypes.guess_type(f)[0] or "application/octet-stream") if os.path.isfile(f) else self.out("","text/plain",404)
        if p in("/login","/signup"): return self.out(open(W+"/y/auth.html","rb").read(),"text/html; charset=utf-8")
        if not (p.startswith("/api/p/auth/") or p=="/api/p/health"):
            st,_,_=self.up("GET","/api/p/auth/check")
            if st!=204:
                return self.out("","text/plain",401) if p.startswith("/api") else self.out("","text/plain",302,[("Location","/login?r="+urllib.parse.quote(self.path))])
        m=re.match(r"/(?:vi|vi_webp)/vid(\d+)/",p)
        if m: return self.out(thumb(int(m[1])),"image/svg+xml")
        if p.startswith("/av/"): return self.out('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><rect width="9" height="9" fill="#357"/></svg>',"image/svg+xml")
        if p=="/api/p/yt/hist" and "/feed/you" in (self.headers.get("Referer") or ""): return self.out(json.dumps({"items":[{**v,"at":now-900*k} for k,v in enumerate(feed)]}),"application/json")
        if p=="/api/p/yt/feed": return self.out(json.dumps({"items":feed,"at":now}),"application/json")
        if p in("/api/p/yt/lib","/api/p/yt/subs"): return self.out(json.dumps(lib),"application/json")
        q=dict(urllib.parse.parse_qsl(u.query))
        if p.startswith("/sb/i/"): return self.out('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450"><rect width="800" height="450" fill="#a21caf"/><path d="M0 0L800 450" stroke="#fff" stroke-width="9"/></svg>',"image/svg+xml")
        m=re.match(r"/api/p/dash/(.+)$",p)
        if m and (m[1]=="vid00000005.mpd" or "vid00000005" in (self.headers.get("Referer") or "")):
            n="m.mpd" if m[1].endswith(".mpd") else os.path.basename(m[1]); fp=MEDIA+"dash/"+n
            return self.out(open(fp,"rb").read(),"application/dash+xml" if n=="m.mpd" else ("video/webm" if n.endswith("webm") else "video/mp4")) if os.path.isfile(fp) else self.out("","text/plain",404)
        if m:
            n="m.mpd" if m[1].endswith(".mpd") else os.path.basename(m[1]); fp=MEDIA+"dash/"+n
            return self.out(open(fp,"rb").read(),"application/dash+xml" if n=="m.mpd" else "video/mp4") if os.path.isfile(fp) else self.out("","text/plain",404)
        if p=="/latest_version":
            b=open(MEDIA+"v.mp4","rb").read(); r=re.match(r"bytes=(\d+)-(\d*)",self.headers.get("Range") or "")
            if not r: return self.out(b,"video/mp4",200,[("Accept-Ranges","bytes")])
            a=int(r[1]); e=min(int(r[2]) if r[2] else a+2000000,len(b)-1)
            return self.out(b[a:e+1],"video/mp4",206,[("Content-Range",f"bytes {a}-{e}/{len(b)}"),("Accept-Ranges","bytes")])
        m=re.match(r"/api/v1/videos/vid(\d+)$",p)
        if m:
            i=int(m[1]); d="Eine Nacht, ein Abteil und 1.400 Kilometer: Ich fahre mit dem Nachtzug bis hinter den Polarkreis.\n\nUnterwegs geht es um Fahrkarten, Schlafen im Zug und das beste Frühstück im Speisewagen.\n\n0:00 Abfahrt am Abend\n2:10 Das Abteil\n5:45 Speisewagen\n8:20 Ankunft\n\n"+"Mehr dazu im nächsten Teil der Reise durch den Norden.\n"*14
            rel=[] if q.get("fast") else [{"type":"video","videoId":v["id"],"title":v["title"],"author":v["author"],"authorId":v["authorId"],"lengthSeconds":v["len"],"viewCount":v["views"],"viewCountText":str(v["views"])} for v in feed if v["id"]!="vid"+m[1]]
            v=feed[i%16]
            if i==6:                            # everything a watch page can have
                C=lambda l,c:{"label":l,"language_code":c,"url":"/api/v1/captions/w?label="+c}
                full={"keywords":["Nachtzug","Norwegen"],"authorVerified":True,"chatToken":"c0","chatReplay":True,"relatedContinuation":"" if q.get("fast") else "r1","captions":[C("Deutsch","de"),C("English","en")],
                    "descriptionHtml":'Ab <a href="/watch?v=vid00000006&t=130">2:10</a> geht es ins Abteil.<br><br>'+"Mehr dazu.<br>"*40+'Kanal: <a href="/channel/UC%022d">Bergzeit</a><br>'%1+"Ende.<br>"*30}
            else: full={}
            return self.out(json.dumps({"videoId":"vid"+m[1],"partial":bool(q.get("fast")),"title":v["title"],"author":v["author"],"authorId":v["authorId"],"authorThumbnails":[{"url":"/av/1.svg","width":88}],"subCountText":"" if q.get("fast") else ("92.800 Abonnenten" if i==4 else "128K"),"likeCount":1904,"viewCount":v["views"],"published":v["published"],"lengthSeconds":594,"description":d,"descriptionHtml":d,"keywords":[],"captions":[{"label":"Deutsch","language_code":"de","url":"/api/v1/captions/x?label=Deutsch"}],"adaptiveFormats":[{"x":1}] if i in(4,5) else [],"storyboards":[{"templateUrl":"https://i.ytimg.com/sb/x$M.jpg","width":160,"height":90,"count":25,"interval":4000,"storyboardWidth":5,"storyboardHeight":5}],"formatStreams":[{"itag":"18","url":"x"}],"recommendedVideos":rel,**full}),"application/json")
        if p=="/api/v1/captions/w":
            w=["Der Nachtzug fährt pünktlich in Hamburg ab.","Im Speisewagen gibt es heute Suppe und frisches Brot.","Das Abteil ist kleiner als gedacht, aber der Nachtzug bleibt ruhig.","Hinter dem Fenster zieht der Norden vorbei."]
            f=lambda t:"%02d:%02d:%02d.000"%(t//3600,t//60%60,t%60)
            return self.out("WEBVTT\n\n"+"\n\n".join(f"{f(k*9)} --> {f(k*9+8)}\n{w[k%4]}" if "de" in u.query else f"{f(k*9)} --> {f(k*9+8)}\nLine {k} of the night train." for k in range(64)),"text/vtt")
        if p.endswith("/related"): return self.out(json.dumps({"recommendedVideos":[{"type":"video","videoId":"more%07d"%k,"title":"Nachschub %d"%k,"author":"Bergzeit","authorId":"UC%022d"%1,"lengthSeconds":300,"viewCount":900} for k in range(8)],"continuation":""}),"application/json")
        if p=="/api/v1/chat": return self.out(json.dumps({"items":[{"id":"m%d"%k,"author":"Gast %d"%k,"text":"Chatzeile %d"%k,"offsetMs":k*400} for k in range(40)],"next":""}),"application/json")
        # AUDIT
        V=lambda v:{"type":"video","videoId":v["id"],"title":v["title"],"author":v["author"],"authorId":v["authorId"],"lengthSeconds":v["len"],"viewCount":v["views"],"published":v["published"],"description":"Beschreibung zum Video mit etwas mehr Text."}
        if p.startswith("/api/v1/search") and "suggestions" in p: return self.out(json.dumps({"suggestions":["nachtzug","nachtzug norden","nachtzug test","nachtzug schweden"]}),"application/json")
        if p=="/api/v1/trending": return self.out(json.dumps([V(v) for v in feed]),"application/json")
        if p.startswith("/api/v1/search"): return self.out(json.dumps([{"type":"channel","author":"Nachtzug","authorId":"UC%022d"%3,"subCount":128000,"videoCount":44,"authorThumbnails":[{"url":"/av/3.svg","width":176}],"description":"Reisen auf Schienen"},{"type":"playlist","title":"Alle Nachtzugreisen","playlistId":"PL1","author":"Nachtzug","videoCount":12,"videos":[{"videoId":"vid00000003"}]}]+[V(v) for v in feed]),"application/json")
        m=re.match(r"/api/v1/channels/(UC\d+)(/\w+)?",p)
        if m:
            if m[2]=="/community":
                T=[{"url":"/vi/vid00000004/hq720.jpg","width":1280,"height":1280}]; L="Neue Folge am Freitag. Was wollt ihr als Naechstes sehen? "*6
                A=[None,{"type":"image","imageThumbnails":T},{"type":"video",**V(feed[2])},{"type":"multiImage","images":[T,T,T],"imageThumbnails":T},{"type":"poll","totalVotes":1200,"choices":[{"text":"Norwegen"},{"text":"Schweden"},{"text":"Schottland"}]}]
                return self.out(json.dumps({"authorId":m[1],"comments":[{"author":"Nachtzug","commentId":"p%d"%k,"content":L,"contentHtml":L+'<br><a href="/watch?v=vid00000006">Zum Video</a>',"publishedText":"vor %d Tagen"%(k+1),"published":now-86400*(k+1),"likeCount":1240-k,"replyCount":12,**({"attachment":a} if a else {})} for k,a in enumerate(A*2)]}),"application/json")
            if m[2]: return self.out(json.dumps({"videos":[V(v) for v in feed],"playlists":[]}),"application/json")
            return self.out(json.dumps({"author":"Nachtzug","authorId":m[1],"subCount":128000,"videoCount":44,"authorThumbnails":[{"url":"/av/3.svg","width":176}],"authorBanners":[],"description":"Reisen auf Schienen","tabs":["videos","shorts","playlists","community"],"latestVideos":[V(v) for v in feed]}),"application/json")
        if p.startswith("/api/v1/comments/"):
            LOG.append([self.path])
            n=int(q.get("continuation","p0")[1:]) if q.get("continuation","p0")[0]=="p" else -1
            if n<0: return self.out(json.dumps({"comments":[{"author":"Antwort %d"%k,"authorId":"UC%022d"%k,"content":"Stimmt, sehe ich auch so.","likeCount":3,"published":now-9000} for k in range(3)]}),"application/json")
            C=[("Lena W.","Die Szene im Speisewagen ist großartig. Genau so fühlt sich Reisen an."),("tobi_faehrt","Kleiner Tipp: Das Abteil auf der linken Seite nehmen, da sieht man morgens das Meer. "*7),("Schienenherz","Wie hast du den Ton so sauber hinbekommen?"),("Marek","Gebucht. Danke für die Idee!")]
            return self.out(json.dumps({"commentCount":412,"comments":[{"author":C[k%4][0],"authorId":"UC%022d"%k,"content":C[k%4][1],"likeCount":214-k,"published":now-86400*(2+k),**({"replies":{"replyCount":3,"continuation":"r1"}} if k==0 else {})} for k in range(20)],"continuation":"p%d"%(n+1) if n<2 else None}),"application/json")
        if p.startswith("/api/v1/"): return self.out("[]","application/json")
        if p.startswith("/api/"):
            if self.command=="POST": LOG.append([p,re.sub(r"(th_session=\w+)[^;]*",r"\1",self.headers.get("Cookie") or "")[:60]])
            st,b,h=self.up(self.command,self.path,body)
            return self.out(b,dict(h).get("Content-Type","application/json"),st,[(k,v) for k,v in h if k.lower() in("set-cookie","location")])
        self.out(open(W+"/index.html").read().replace("__V__","x"),"text/html; charset=utf-8")
    do_GET=do_POST=do_HEAD=go
if os.environ.get("WL"): lib["wl"]=[dict(v) for v in feed[:8]]
ThreadingHTTPServer(("127.0.0.1",8080),H).serve_forever()
