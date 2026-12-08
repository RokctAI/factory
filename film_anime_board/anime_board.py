"""Anime storyboard for one microdrama episode, from the film repo's character files and
epNN_storyboard.md table. CPU only (Animagine XL 4.0 + IP-Adapter face lock).
Usage: anime_board.py FILM_MICRODRAMA_DIR SERIES EP   (e.g. film/microdrama glass_sneakers 01)
Writes <series>/anime/characters/<name>.png (one actor picture per character, drawn once)
and <series>/episodes/epEP_anime/NN.png + epEP_anime_frames.jpg. Skips pictures that exist,
so a re-run resumes. Calls COMMIT_CMD (env) after each picture so progress is saved.
Prints no story text (the factory is public)."""
import os, re, sys, time, gc, subprocess, pathlib, torch
from PIL import Image, ImageDraw
torch.set_num_threads(4)
ROOT, SERIES, EP = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
sys.path.insert(0, str(ROOT / "storyboard_tool"))
from auto_board import load_cast, who  # same name matching as the stick-figure tool
S = ROOT / SERIES; OUT = S / "anime"; (OUT / "cast").mkdir(parents=True, exist_ok=True)
EPD = S / "episodes" / f"ep{EP}_board"; EPD.mkdir(parents=True, exist_ok=True)
t0 = time.time(); log = lambda *a: print(f"[{time.time()-t0:6.0f}s]", *a, flush=True)
save = lambda: subprocess.run(os.environ.get("COMMIT_CMD", "true"), shell=True)
STYLE = "anime screencap, masterpiece, high score, absurdres, South African township setting"
NEG = "light skin, pale skin, tan skin, european features, thin nose, straight hair, crop top, midriff, tank top, shorts, bare legs, miniskirt, sunglasses, cleavage, revealing clothes, sexy, seductive, bare shoulders, large breasts, picture frame, mirror, blue hair, purple hair, grey hair, abstract, multiple faces, floating heads, extra people, disembodied face, collage, light streaks, swirls, glitter, lowres, bad anatomy, bad hands, extra fingers, text, watermark, signature, worst quality, low score, blurry, white people, east asian"
W, H, STEPS = 768, 1344, 20   # vertical 9:16

def desc(name):
    t = (S / "characters" / (re.sub(r"[^a-z]+", "_", name.lower()).strip("_") + ".md"))
    t = t.read_text() if t.exists() else next(f.read_text() for f in (S / "characters").glob("*.md") if f.read_text().startswith("# " + name))
    g = lambda k: ((re.search(rf"\*\*{k}:\*\*(.*)", t) or [None, ""])[1]).strip()
    low = t.lower(); fem = len(re.findall(r"\b(she|her)\b", low)) > len(re.findall(r"\b(he|his|him)\b", low))
    age = int(re.sub(r"\D", "", g("Age"))[:2] or 30)
    stage = "teenager" if age < 20 else "young adult" if age < 30 else "adult" if age < 40 else "middle-aged, mature" if age < 60 else "elderly, old"
    look = g("Look").split(".")[0]; cloth = g("Clothing").split(".")[0].split(",")[0]
    return f"{'1girl' if fem else '1boy'}, black South African {'woman' if fem else 'man'}, deep dark brown skin, African facial features, broad nose, full lips, kinky coily hair, {stage}, {age} years old, modest everyday clothes, realistic proportions, {look}, {cloth}"

from diffusers import StableDiffusionXLPipeline
pipe = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", torch_dtype=torch.float32)
g = lambda: torch.Generator().manual_seed(int(os.environ.get("SEED","7")))
cast = load_cast(S)
actor = {}
for name, _, _ in cast:                      # 1. one actor picture per character
    f = OUT / "cast" / (re.sub(r"[^a-z]+", "_", name.lower()).strip("_") + ".png"); actor[name] = f
    if f.exists() and f.stem not in os.environ.get("REDRAW", "").split(","): continue
    pipe(f"{desc(name)}, solo, upper body, looking at viewer, plain grey background, character portrait, {STYLE}",
         negative_prompt=NEG, width=832, height=1216, num_inference_steps=STEPS, guidance_scale=5.0, generator=g()).images[0].save(f)
    log("actor picture", f.name); save()

rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in (S / "episodes" / f"ep{EP}_storyboard.md").read_text().splitlines()
        if re.match(r"\|\s*\d+\s*\|", l)]
REDRAW = os.environ.get("REDRAW", "").split(",")
def frame_of(sh):
    return ("extreme close-up, macro" if "extreme" in sh else "close-up" if "close" in sh else "wide shot, full body, detailed face, visible mouth" if "wide" in sh
            else "two people, medium shot" if "two-shot" in sh else "over the shoulder shot" if "shoulder" in sh else "medium shot")
def todo(r):
    f = EPD / f"{int(r[0]):02d}.png"
    return f, (not f.exists()) or f.stem in REDRAW
# 2a. object/insert shots (no characters): plain model, no face lock
for r in rows:
    f, need = todo(r)
    if not need or who(r[3], cast): continue
    pipe(f"{r[3]} white canvas sneaker shoe clearly visible, sewing machine, no humans, still life, object focus, workshop table, clearly drawn shapes, {frame_of(r[2].lower())}, detailed, cinematic lighting, {STYLE}",
         negative_prompt=NEG, width=W, height=H, num_inference_steps=STEPS, guidance_scale=6.0, generator=g()).images[0].save(f)
    log("panel", f.name); save(); gc.collect()
# 2b. character shots: face locked to the actor picture of the first character named
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors",
                     image_encoder_folder="models/image_encoder")
pipe.set_ip_adapter_scale(0.55)
pipe.enable_vae_tiling(); pipe.enable_vae_slicing()  # runner died decoding a panel (out of memory)
for r in rows:
    f, need = todo(r); people = who(r[3], cast)
    if not need or not people: continue
    chars = ", ".join(desc(p) for p, _ in people[:2])
    pipe(f"{chars}, {r[3]}, {frame_of(r[2].lower())}, cinematic lighting, {STYLE}", negative_prompt=NEG,
         ip_adapter_image=Image.open(actor[people[0][0]]), width=W, height=H, num_inference_steps=STEPS,
         guidance_scale=5.0, generator=g()).images[0].save(f)
    log("panel", f.name); save(); gc.collect()

# 3. contact sheet with shot number, time and shot type
ims = [Image.open(EPD / f"{int(r[0]):02d}.png").resize((384, 672)) for r in rows]
cols = 3; sheet = Image.new("RGB", (cols * 394 + 10, ((len(ims) + cols - 1) // cols) * 712 + 10), "white"); d = ImageDraw.Draw(sheet)
for i, (im, r) in enumerate(zip(ims, rows)):
    x, y = 10 + (i % cols) * 394, 10 + (i // cols) * 712
    sheet.paste(im, (x, y)); d.text((x, y + 676), f"{r[0]}  {r[1]}  {r[2]}"[:60], fill="black")
sheet.save(S / "episodes" / f"ep{EP}_anime_frames.jpg", quality=88); log("sheet done"); save()
