#!/usr/bin/env python3
"""The TV interface, driven like a remote does it, in a real browser. No YouTube, no account and no TV needed.

    pip install playwright        # the browser is the installed Chrome or Chromium (or CHROME=/path)
    python3 tests/tv/run.py       # everything (about ten minutes); or: run.py pages home

Needs ffmpeg for two small test videos (made once, kept in tests/tv/.cache). Pictures of the screens: .cache/shots."""
import hashlib, json, os, secrets, shutil, subprocess, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT, CACHE = os.path.join(HERE, "../.."), os.path.join(HERE, ".cache")
SUITES = ["parity", "pages", "home", "watch", "seek", "accounts", "small", "wheel", "posts", "mini"]
# pages: "Watch later" with videos in it, and a server that lets guests in (once more without)
RUNS = {"pages": [{"WL": "1", "GUEST": "1", "HT_GUESTS": "1"}, {"WL": "1"}], "parity": [{"WL": "1"}]}
PASSWORD = secrets.token_hex(8)


def media():
    if os.path.exists(CACHE + "/dash/m.mpd"):
        return
    os.makedirs(CACHE + "/dash", exist_ok=True)
    run = lambda *a: subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)
    run("-f", "lavfi", "-i", "gradients=s=640x360:r=10:d=594", "-f", "lavfi", "-i", "sine=d=594", "-c:v", "libx264",
        "-preset", "ultrafast", "-g", "20", "-c:a", "aac", "-b:a", "48k", "-movflags", "+faststart", CACHE + "/v.mp4")
    run("-f", "lavfi", "-i", "gradients=s=3840x2160:r=10:d=90", "-f", "lavfi", "-i", "sine=d=90", "-filter_complex", "[0:v]split[a][b];[a]scale=1920:1080[h]",
        "-map", "[h]", "-map", "[b]", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast", "-profile:v", "baseline", "-pix_fmt", "yuv420p", "-g", "20", "-sc_threshold", "0",
        "-c:a", "aac", "-seg_duration", "2", "-adaptation_sets", "id=0,streams=0 id=1,streams=1 id=2,streams=2", "-f", "dash", CACHE + "/dash/m.mpd")


def users(state):
    out = {}
    for n in ("mija", "meja"):
        s = secrets.token_bytes(16)
        out[n] = {"salt": s.hex(), "hash": hashlib.pbkdf2_hmac("sha256", PASSWORD.encode(), s, 600000).hex(), "gen": 1, "created": 1}
    with open(state + "/users.json", "w") as f:
        json.dump(out, f)


def one(suite, extra):
    state = tempfile.mkdtemp(prefix="th-tv-")
    users(state)
    env = {**os.environ, "HT_STATE": state, "HT_ACCOUNTS": "1", "HT_YT_PROXY": "", "HT_SABR": "0", "HT_WARP_ROTATE": "0", "HT_BIND": "127.0.0.1",
           "HT_PORT": "3010", "HT_PUBLIC_URL": "http://localhost:8080", "TV_MEDIA": CACHE, "TV_SHOTS": CACHE + "/shots", "TV_PW": PASSWORD, **extra}
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "env": env}
    ps = [subprocess.Popen([sys.executable, f], **quiet) for f in (ROOT + "/server/tubehaus_server.py", HERE + "/mock.py")]
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen("http://localhost:8080/api/p/health", timeout=2)
                break
            except OSError:
                time.sleep(.5)
        return subprocess.run([sys.executable, HERE + "/" + suite + ".py"], env=env, timeout=600).returncode == 0
    finally:
        for p in ps:
            p.terminate()
            p.wait()
        shutil.rmtree(state, True)


if __name__ == "__main__":
    os.makedirs(CACHE + "/shots", exist_ok=True)
    media()
    failed = []
    for s in sys.argv[1:] or SUITES:
        for extra in RUNS.get(s, [{}]):
            print("==", s, *extra, flush=True)
            if not one(s, extra):
                failed.append(s)
    print("failed: " + ", ".join(failed) if failed else "all good")
    sys.exit(bool(failed))
