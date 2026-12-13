"""CPU text-to-video test for one model. Usage: vt.py MODEL CLIP_ID OUT.mp4
Loads the text encoder alone, encodes, frees it, then loads the video model in fp32
(runner CPUs are slow in bf16), so peak RAM stays under the 16 GB runner limit."""
import sys, time, gc, json, torch
from huggingface_hub import snapshot_download
from diffusers.utils import export_to_video
torch.set_num_threads(4)
M, CLIP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
# Same character in both clips, to judge consistency between separate generations.
CHAR = "a young Black South African woman teacher with short natural hair, round gold glasses and a mustard cardigan"
PROMPTS = {
 "a": f"Close-up of {CHAR}, standing in a sunny classroom, smiling warmly and nodding while she talks to the camera. Soft daylight, shallow depth of field, realistic film look.",
 "b": f"Medium shot of {CHAR}, sitting at a wooden kitchen table at night reading a letter, a small lamp lighting her face, she looks up thoughtfully. Realistic film look.",
}
NEG = "worst quality, blurry, jittery, distorted face, deformed hands, extra fingers, text, watermark, cartoon"
P = PROMPTS[CLIP]; t0 = time.time(); g = torch.Generator().manual_seed(7)
log = lambda *a: print(f"[{time.time()-t0:7.0f}s]", *a, flush=True)
step_cb = lambda p, i, t, k: (log("step", i), k)[1]

if M == "wan21_1p3b":
    from diffusers import WanPipeline, AutoencoderKLWan, WanTransformer3DModel
    from transformers import UMT5EncoderModel, AutoTokenizer
    R = snapshot_download("Wan-AI/Wan2.1-T2V-1.3B-Diffusers")
    te = UMT5EncoderModel.from_pretrained(R, subfolder="text_encoder", torch_dtype=torch.bfloat16)
    pipe = WanPipeline.from_pretrained(R, text_encoder=te, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        pe, npe = pipe.encode_prompt(P, NEG, do_classifier_free_guidance=True, device="cpu")
    del te; pipe.text_encoder = None; gc.collect(); log("text encoded")
    pipe.transformer = WanTransformer3DModel.from_pretrained(R, subfolder="transformer", torch_dtype=torch.float32)
    pipe.vae = AutoencoderKLWan.from_pretrained(R, subfolder="vae", torch_dtype=torch.float32)
    pe, npe = pe.float(), npe.float(); log("loaded")
    W, H, F, FPS, STEPS = 512, 320, 17, 16, 20
    v = pipe(prompt_embeds=pe, negative_prompt_embeds=npe, width=W, height=H, num_frames=F,
             num_inference_steps=STEPS, guidance_scale=5.0, generator=g, callback_on_step_end=step_cb).frames[0]
elif M == "cogvideox_2b":
    from diffusers import CogVideoXPipeline, CogVideoXTransformer3DModel, AutoencoderKLCogVideoX
    from transformers import T5EncoderModel
    R = snapshot_download("THUDM/CogVideoX-2b")
    te = T5EncoderModel.from_pretrained(R, subfolder="text_encoder", torch_dtype=torch.bfloat16)
    pipe = CogVideoXPipeline.from_pretrained(R, text_encoder=te, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        pe, npe = pipe.encode_prompt(P, NEG, do_classifier_free_guidance=True, device="cpu")
    del te; pipe.text_encoder = None; gc.collect(); log("text encoded")
    pipe.transformer = CogVideoXTransformer3DModel.from_pretrained(R, subfolder="transformer", torch_dtype=torch.float32)
    pipe.vae = AutoencoderKLCogVideoX.from_pretrained(R, subfolder="vae", torch_dtype=torch.float32)
    pipe.vae.enable_tiling(); pipe.vae.enable_slicing()
    pe, npe = pe.float(), npe.float(); log("loaded")
    W, H, F, FPS, STEPS = 720, 480, 25, 8, 20
    v = pipe(prompt_embeds=pe, negative_prompt_embeds=npe, width=W, height=H, num_frames=F,
             num_inference_steps=STEPS, guidance_scale=6.0, use_dynamic_cfg=True, generator=g,
             callback_on_step_end=step_cb).frames[0]
elif M == "ltx_2b_t2v":
    # LTX-Video 2B distilled 0.9.8, text-to-video (image-to-video was already tested in the sandbox).
    from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
    from transformers import T5EncoderModel
    R = snapshot_download("Lightricks/LTX-Video-0.9.7-distilled", allow_patterns=["*.json", "*.txt", "*.model", "tokenizer/*", "text_encoder/*", "vae/*"])
    CK = snapshot_download("Lightricks/LTX-Video", allow_patterns=["ltxv-2b-0.9.8-distilled.safetensors"])
    te = T5EncoderModel.from_pretrained(R, subfolder="text_encoder", torch_dtype=torch.bfloat16)
    pipe = LTXConditionPipeline.from_pretrained(R, text_encoder=te, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        pe, pm, _, _ = pipe.encode_prompt(P, NEG, do_classifier_free_guidance=False, device="cpu")
    del te; pipe.text_encoder = None; gc.collect(); log("text encoded")
    pipe.transformer = LTXVideoTransformer3DModel.from_single_file(f"{CK}/ltxv-2b-0.9.8-distilled.safetensors", torch_dtype=torch.float32)
    pipe.vae = AutoencoderKLLTXVideo.from_pretrained(R, subfolder="vae", torch_dtype=torch.float32)
    pipe.vae.enable_tiling(); pe = pe.float(); log("loaded")
    W, H, F, FPS, STEPS = 832, 480, 97, 24, 8
    v = pipe(prompt_embeds=pe, prompt_attention_mask=pm, width=W, height=H, num_frames=F,
             timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03], guidance_scale=1.0, decode_timestep=0.05,
             decode_noise_scale=0.025, num_inference_steps=STEPS, generator=g, callback_on_step_end=step_cb).frames[0]
elif M == "ltx_anime_i2v":
    # Anime look: draw one anime still of the character (Animagine XL 4.0, SDXL anime finetune),
    # then animate it with LTX-Video 2B image-to-video. Same still for both clips = same character.
    import os
    from diffusers import StableDiffusionXLPipeline, LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
    from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
    from transformers import T5EncoderModel
    from PIL import Image
    W, H, F, FPS, STEPS = 512, 768, 73, 24, 8
    still = "out/anime_still.png"
    if not os.path.exists(still):
        sd = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", torch_dtype=torch.float32)
        img = sd("1girl, solo, young african woman, dark skin, short black natural hair, round gold glasses, mustard cardigan, white shirt, upper body, looking at viewer, gentle smile, classroom background, anime screencap, masterpiece, high score, absurdres",
                 negative_prompt="lowres, bad anatomy, bad hands, text, watermark, worst quality, low score, blurry",
                 width=832, height=1216, num_inference_steps=25, guidance_scale=5.0, generator=torch.Generator().manual_seed(3)).images[0]
        img.save(still); del sd; gc.collect(); log("still drawn")
    P = {"a": "Anime style. The young woman with glasses smiles and talks to the camera, nodding gently, her hair moving slightly, warm classroom light. 2D anime animation.",
         "b": "Anime style. The young woman with glasses looks surprised, raises her eyebrows, then laughs and tilts her head, blinking. 2D anime animation."}[CLIP]
    R = snapshot_download("Lightricks/LTX-Video-0.9.7-distilled", allow_patterns=["*.json", "*.txt", "*.model", "tokenizer/*", "text_encoder/*", "vae/*"])
    CK = snapshot_download("Lightricks/LTX-Video", allow_patterns=["ltxv-2b-0.9.8-distilled.safetensors"])
    te = T5EncoderModel.from_pretrained(R, subfolder="text_encoder", torch_dtype=torch.bfloat16)
    pipe = LTXConditionPipeline.from_pretrained(R, text_encoder=te, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        pe, pm, _, _ = pipe.encode_prompt(P, NEG, do_classifier_free_guidance=False, device="cpu")
    del te; pipe.text_encoder = None; gc.collect(); log("text encoded")
    pipe.transformer = LTXVideoTransformer3DModel.from_single_file(f"{CK}/ltxv-2b-0.9.8-distilled.safetensors", torch_dtype=torch.float32)
    pipe.vae = AutoencoderKLLTXVideo.from_pretrained(R, subfolder="vae", torch_dtype=torch.float32)
    pipe.vae.enable_tiling(); pe = pe.float(); log("loaded")
    cond = [LTXVideoCondition(image=Image.open(still).convert("RGB").resize((W, H)), frame_index=0)]
    v = pipe(conditions=cond, prompt_embeds=pe, prompt_attention_mask=pm, width=W, height=H, num_frames=F,
             timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03], guidance_scale=1.0, decode_timestep=0.05,
             decode_noise_scale=0.025, image_cond_noise_scale=0.0, num_inference_steps=STEPS, generator=g,
             callback_on_step_end=step_cb).frames[0]
else:
    sys.exit(f"unknown model {M}")
gen = time.time() - t0
export_to_video(v, OUT, fps=FPS)
json.dump({"model": M, "clip": CLIP, "width": W, "height": H, "frames": F, "fps": FPS, "seconds": round(F / FPS, 2),
           "steps": STEPS, "total_s": round(gen), "prompt": P}, open(OUT + ".json", "w"), indent=1)
log("done", OUT)
