import argparse, json, os, random, subprocess, tempfile, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TOPICS = json.loads((ROOT / "content/topics.json").read_text(encoding="utf-8"))

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    ]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0,0), test, font=fnt)[2] <= max_width:
            line = test
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def draw_scene(path, caption, index, total, size):
    W, H = size
    im = Image.new("RGB", size, "#121820")
    d = ImageDraw.Draw(im)
    # subtle background panels
    d.rounded_rectangle((int(W*.06), int(H*.08), int(W*.94), int(H*.76)),
                        radius=int(W*.035), fill="#1b2631", outline="#34414c", width=max(2,W//500))
    # desk lamp glow
    d.ellipse((int(W*.68), int(H*.12), int(W*.94), int(H*.38)), fill="#3b3220")
    d.polygon([(int(W*.75),int(H*.22)),(int(W*.91),int(H*.22)),(int(W*.98),int(H*.64)),(int(W*.68),int(H*.64))], fill="#252b2d")
    # character: consistent round white head + charcoal hoodie
    cx, cy = int(W*.5), int(H*.43)
    d.rounded_rectangle((cx-int(W*.16), cy+int(H*.08), cx+int(W*.16), cy+int(H*.34)),
                        radius=int(W*.09), fill="#20252c", outline="#05080b", width=max(5,W//150))
    d.ellipse((cx-int(W*.145), cy-int(W*.15), cx+int(W*.145), cy+int(W*.14)),
              fill="#f2f0e9", outline="#05080b", width=max(5,W//150))
    # eyes and brows
    eye_y = cy-int(H*.025)
    for ex in (cx-int(W*.055), cx+int(W*.055)):
        d.line((ex-int(W*.025), eye_y-int(H*.025), ex+int(W*.025), eye_y-int(H*.03)), fill="#171717", width=max(4,W//220))
        d.ellipse((ex-int(W*.012), eye_y-int(H*.005), ex+int(W*.012), eye_y+int(H*.02)), fill="#101820")
    # closed mouth
    d.line((cx-int(W*.025), cy+int(H*.045), cx+int(W*.025), cy+int(H*.045)), fill="#282828", width=max(3,W//300))
    # visual accent
    d.ellipse((int(W*.12), int(H*.18), int(W*.17), int(H*.23)), fill="#d94b43")
    d.ellipse((int(W*.83), int(H*.53), int(W*.88), int(H*.58)), fill="#73b88b")
    # caption panel
    panel_top = int(H*.76)
    d.rounded_rectangle((int(W*.055), panel_top, int(W*.945), int(H*.95)),
                        radius=int(W*.025), fill="#0a0e13", outline="#e3b84f", width=max(2,W//500))
    f = font(max(24, W//19), True)
    lines = wrap(d, caption, f, int(W*.80))[:4]
    line_h = int(W*.065)
    total_h = len(lines)*line_h
    y = panel_top + (int(H*.19)-total_h)//2
    for line in lines:
        box = d.textbbox((0,0), line, font=f)
        d.text(((W-(box[2]-box[0]))//2, y), line, font=f, fill="#f6f3e9", stroke_width=1, stroke_fill="#111111")
        y += line_h
    # progress marker
    d.text((int(W*.07), int(H*.055)), f"SG FACT 4U  •  {index:02d}/{total:02d}", font=font(max(16,W//42),True), fill="#e3b84f")
    im.save(path, quality=92)

def make_story(topic, longform=False):
    base = [
        topic["hook"],
        f"Today, let's look at {topic['topic'].lower()}.",
        topic["lesson"],
        "The tricky part is that the consequences are often quiet at first.",
        topic["example"],
        "That is why a simple plan can be more powerful than a perfect plan.",
        "Start with what you can control, not what you wish you could control.",
        topic["action"],
        "Keep the habit realistic so you can repeat it next week.",
        "Small steps are not exciting every day, but consistency adds up.",
        "Follow for more simple money lessons. And remember: money is a game of psychology."
    ]
    if longform:
        expanded = []
        for i, sentence in enumerate(base):
            expanded.extend([sentence,
                "Pause and think about how this shows up in everyday life.",
                "The goal is not to be perfect. The goal is to make the next decision a little better."])
        return expanded
    return base

def render(kind):
    longform = kind == "long"
    W,H = (1920,1080) if longform else (1080,1920)
    topic = TOPICS[(int(__import__("datetime").date.today().strftime("%j"))-1) % len(TOPICS)]
    script = make_story(topic, longform)
    outdir = Path(tempfile.mkdtemp(prefix="cartoon_"))
    clips = []
    for i, sentence in enumerate(script, 1):
        img = outdir / f"scene_{i:03d}.jpg"
        wav = outdir / f"voice_{i:03d}.wav"
        mp4 = outdir / f"clip_{i:03d}.mp4"
        draw_scene(img, sentence, i, len(script), (W,H))
        run(["espeak-ng", "-v", "en-us", "-s", "148" if not longform else "142", "-w", str(wav), sentence])
        run(["ffmpeg","-y","-loop","1","-i",str(img),"-i",str(wav),"-c:v","libx264","-tune","stillimage",
             "-c:a","aac","-b:a","128k","-pix_fmt","yuv420p","-shortest","-vf",f"scale={W}:{H},format=yuv420p",
             "-r","25",str(mp4)])
        clips.append(mp4)
    concat = outdir / "concat.txt"
    concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    output = ROOT / ("weekly_story.mp4" if longform else "daily_short.mp4")
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(output)])
    title = f"{topic['topic'].title()} | SG FACT 4U"
    (ROOT / ("weekly_story.txt" if longform else "daily_short.txt")).write_text(
        title + "\n\n" + "Simple money lessons. Follow for more finance facts.\n\n#money #finance #financialliteracy #shorts",
        encoding="utf-8")
    print(f"Created {output}")
    return output, title

def upload(path, title, description):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials(
        None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )
    yt = build("youtube", "v3", credentials=creds)
    privacy = os.getenv("YT_PRIVACY_STATUS", "private")
    body = {"snippet":{"title":title[:100],"description":description,"categoryId":"27","tags":["finance","money habits","financial literacy","SG FACT 4U"]},
            "status":{"privacyStatus":privacy,"selfDeclaredMadeForKids":False}}
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(path), chunksize=-1, resumable=True))
    response = None
    while response is None:
        _, response = req.next_chunk()
    print("Uploaded video ID:", response.get("id"), "privacy:", privacy)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["short","long"], default="short")
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args()
    path, title = render(args.kind)
    meta = path.with_suffix(".txt").read_text(encoding="utf-8").split("\n\n",1)
    if args.upload:
        upload(path, title, meta[1] if len(meta)>1 else "")
