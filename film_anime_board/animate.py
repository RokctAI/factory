"""Turn each anime storyboard panel of an episode into a short moving shot (LTX-Video 2B, image-to-video, CPU),
then join them into one rough episode video. Usage: animate.py FILM_MICRODRAMA_DIR SERIES EP
Writes <series>/episodes/epEP_anime/NN.mp4 and epEP_anime_motion.mp4. Skips shots already made (resumable).
Prints no story text."""
import os, re, sys, gc, time, subprocess, pathlib, torch
from PIL import Image
from huggingface_hub import snapshot_download
from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.utils import export_to_video
from transformers import T5EncoderModel
torch.set_num_threads(4)
ROOT, SERIES, EP = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
EPD = ROOT / SERIES / "episodes" / f"ep{EP}_board"; t0 = time.time()
log = lambda *a: print(f"[{time.time()-t0:6.0f}s]", *a, flush=True)
save = lambda: subprocess.run(os.environ.get("COMMIT_CMD", "true"), shell=True)
rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in (ROOT / SERIES / "episodes" / f"ep{EP}_storyboard.md").read_text().splitlines()
        if re.match(r"\|\s*\d+\s*\|", l)]
W, H, F, FPS = 512, 896, 73, 24   # 3 s vertical
NEG = "worst quality, blurry, jittery, distorted face, deformed hands, morphing, text, watermark"
R = snapshot_download("Lightricks/LTX-Video-0.9.7-distilled", allow_patterns=["*.json", "*.txt", "*.model", "tokenizer/*", "text_encoder/*", "vae/*"])
CK = snapshot_download("Lightricks/LTX-Video", allow_patterns=["ltxv-2b-0.9.8-distilled.safetensors"])
todo = [r for r in rows if (EPD / f"{int(r[0]):02d}.png").exists() and (f"{int(r[0]):02d}" in os.environ.get("REDRAW","").split(",") or not (EPD / f"{int(r[0]):02d}.mp4").exists())]
te = T5EncoderModel.from_pretrained(R, subfolder="text_encoder", torch_dtype=torch.bfloat16)
pipe = LTXConditionPipeline.from_pretrained(R, text_encoder=te, transformer=None, vae=None, torch_dtype=torch.bfloat16)
emb = {}
with torch.no_grad():
    for r in todo:
        pe, pm, _, _ = pipe.encode_prompt(f"2D anime animation. {r[3]} Subtle natural motion, blinking, gentle camera push-in.",
                                          NEG, do_classifier_free_guidance=False, device="cpu")
        emb[r[0]] = (pe.float(), pm)
del te; pipe.text_encoder = None; gc.collect(); log("text encoded", len(todo))
pipe.transformer = LTXVideoTransformer3DModel.from_single_file(f"{CK}/ltxv-2b-0.9.8-distilled.safetensors", torch_dtype=torch.float32)
pipe.vae = AutoencoderKLLTXVideo.from_pretrained(R, subfolder="vae", torch_dtype=torch.float32); pipe.vae.enable_tiling()
for r in todo:
    n = f"{int(r[0]):02d}"; pe, pm = emb[r[0]]
    img = Image.open(EPD / f"{n}.png").convert("RGB").resize((W, H))
    v = pipe(conditions=[LTXVideoCondition(image=img, frame_index=0)], prompt_embeds=pe, prompt_attention_mask=pm,
             width=W, height=H, num_frames=F, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03], guidance_scale=1.0,
             decode_timestep=0.05, decode_noise_scale=0.025, image_cond_noise_scale=0.0, num_inference_steps=8,
             generator=torch.Generator().manual_seed(7)).frames[0]
    export_to_video(v, str(EPD / f"{n}.mp4"), fps=FPS); log("shot", n); save(); gc.collect()
clips = [EPD / f"{int(r[0]):02d}.mp4" for r in rows if (EPD / f"{int(r[0]):02d}.mp4").exists()]
lst = EPD / "list.txt"; lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                str(ROOT / SERIES / "episodes" / f"ep{EP}_anime_motion.mp4")], check=True)
lst.unlink(); log("episode video done"); save()
