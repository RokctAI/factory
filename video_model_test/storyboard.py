"""Anime storyboard panels of one character (Animagine XL 4.0 on CPU). Usage: storyboard.py OUTDIR
Same character tags + same seed in every panel keeps her look; only the scene changes."""
import sys, os, time, torch
from diffusers import StableDiffusionXLPipeline
torch.set_num_threads(4); out = sys.argv[1]; os.makedirs(out, exist_ok=True); t0 = time.time()
CHAR = "1girl, solo, young african woman, dark skin, very short black afro hair, round gold glasses, mustard cardigan, white shirt"
PANELS = {
 "p0_african_portrait": "portrait, deep dark brown skin, African facial features, broad nose, full lips, coily natural hair, warm smile, sunny Soweto street background, upper body",

 "p1_letter": "sitting at a kitchen table at night, reading a letter, worried expression, desk lamp light, medium shot",
 "p2_door": "standing in a doorway, shocked expression, hand on door frame, dim hallway, full body",
 "p3_phone": "close-up, crying, holding a phone to her ear, tears, rainy window behind her",
 "p4_street": "walking on a busy township street at sunset, determined expression, wide shot",
}
NEG = "light skin, pale skin, european features, lowres, bad anatomy, bad hands, text, watermark, worst quality, low score, blurry, long hair, straight hair"
sd = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", torch_dtype=torch.float32)
for k, scene in PANELS.items():
    if os.environ.get("ONLY") and k != os.environ["ONLY"]: continue
    f = f"{out}/storyboard_{k}.png"
    if os.path.exists(f): continue
    sd(f"{CHAR}, {scene}, anime screencap, masterpiece, high score, absurdres", negative_prompt=NEG, width=832, height=1216,
       num_inference_steps=20, guidance_scale=5.0, generator=torch.Generator().manual_seed(3)).images[0].save(f)
    print(f"[{time.time()-t0:6.0f}s] {k}", flush=True)
