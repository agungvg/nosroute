"""Render the NosRoute demo video from PIL slides + ffmpeg (captioned, ~105s)."""
import pathlib, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
W, H = 1280, 720
PAPER, INK, MUT, GREEN, GOLD, CARD, LINE = (244,241,232),(20,32,26),(92,106,97),(14,92,63),(199,154,46),(255,253,246),(216,210,194)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def f(p,s): return ImageFont.truetype(p,s)

SCENES = [
 (10, "title", "NosRoute", "The GPU job router for Nosana.\nTell it the workload — it picks the market."),
 (15, "kpi", "49 markets. One decision.", "RTX 3060 community at ~$0.036/hr to Pro 6000 class at ~$2.34/hr.\nPicking by eye wastes money — or OOMs your model."),
 (20, "route", "16 GB · 60 min · cheapest", "Every market that fits (15% VRAM overhead included)\nis filtered and ranked deterministically."),
 (15, "winner", "nvidia-3090-community — est. $0.144", "About 70% below the $0.479 median eligible market.\n28 eligible · 21 rejected, each with a stated reason."),
 (15, "profiles", "Cheapest. Balanced. Fastest. Reliable.", "One switch re-ranks: premium 3090 for reliability,\n5090 for speed. Same inputs, same ranking, every time."),
 (15, "job", "A validated job definition, ready to post", "ollama · vLLM · embeddings · image-gen · agent-sandbox · batch\nYou post with your own wallet or credits. NosRoute never signs."),
 (10, "cli", "Agents get the same brain", "$ nosroute route --live --vram 16 --minutes 60\nCLI + MCP server · zero dependencies · 24 tests · MIT"),
 (10, "road", "Route before you spend", "Milestones: live posting loop → measured throughput\nbenchmarks → agent gateway with budget guardrails."),
]

def slide(kind, title, body):
    img = Image.new("RGB", (W,H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([0,0,W,10], fill=GREEN)
    logo = Image.open(ROOT/"assets/logo.png").convert("RGBA")
    if kind == "title":
        img.paste(logo.resize((340,340)), (W//2-170, 60), logo.resize((340,340)))
        d.text((W//2,470), title, font=f(FB,72), anchor="mm", fill=INK)
        y=545
    else:
        small = logo.resize((92,92)); img.paste(small,(56,44),small)
        d.text((170,90), "NOSROUTE", font=f(FB,30), anchor="lm", fill=GREEN)
        for i,line in enumerate(textwrap.wrap(title,34)):
            d.text((70,215+i*62), line, font=f(FB,52), fill=INK)
        y=215+62*len(textwrap.wrap(title,34))+26
        if kind in ("winner","route"):
            d.rounded_rectangle([70,y,W-70,y+86],18,fill=CARD,outline=LINE,width=2)
            d.rectangle([70,y,80,y+86],fill=GOLD)
            txt = "est. $0.1440 / 60 min · 0.5504 NOS · 24 GB VRAM" if kind=="winner" else "required VRAM 18.4 GB · budget-aware · premium/community policy"
            d.text((105,y+43), txt, font=f(FM,30), anchor="lm", fill=INK); y+=116
        if kind=="cli":
            d.rounded_rectangle([70,y,W-70,y+86],14,fill=INK)
            d.text((100,y+43), body.split("\n")[0], font=f(FM,29), anchor="lm", fill=(217,242,226)); y+=116
            body="\n".join(body.split("\n")[1:])
    for i,line in enumerate(body.split("\n")):
        d.text((W//2 if kind=="title" else 70, y+i*44), line, font=f(FR,33),
               anchor="mm" if kind=="title" else "lm", fill=MUT)
    d.text((70,H-42), "Prices are estimates from public Nosana market fields · no live job posted in this demo",
           font=f(FR,21), fill=MUT)
    return img

tmp = ROOT/"video"/"_frames"; tmp.mkdir(parents=True, exist_ok=True)
parts=[]
for i,(dur,kind,title,body) in enumerate(SCENES):
    png = tmp/f"s{i}.png"; slide(kind,title,body).save(png)
    mp4 = tmp/f"s{i}.mp4"; parts.append(mp4)
    subprocess.run(["ffmpeg","-y","-loop","1","-i",str(png),"-t",str(dur),"-r","30",
        "-vf","scale=1280:720,format=yuv420p","-c:v","libx264","-preset","medium","-crf","20",str(mp4)],
        check=True, capture_output=True)
lst = tmp/"list.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
total = sum(s[0] for s in SCENES)
out = ROOT/"video"/"nosroute-demo.mp4"
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(lst),
    "-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=44100","-t",str(total),
    "-c:v","copy","-c:a","aac","-shortest",str(out)], check=True, capture_output=True)
print(out, out.stat().st_size, "seconds", total)
