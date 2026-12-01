import json, sys, time, urllib.request, random
P = "cinematic close-up portrait photo of a young woman astronomer at night, warm golden rim light, soft freckles, detailed skin texture, natural skin pores, brown eyes looking at camera, gentle smile, loose dark curly hair, wearing a mustard yellow knit sweater, out-of-focus observatory telescope and starry sky bokeh behind her, 85mm lens, f/1.8, shallow depth of field, film grain, high detail, photorealistic"
N = "cartoon, painting, illustration, 3d render, deformed, distorted face, bad anatomy, extra fingers, blurry, lowres, watermark, text, plastic skin, oversaturated"
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 718281
wf = {
 "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "realisticVision_v51.safetensors"}},
 "2": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": "lcm_lora_sd15.safetensors", "strength_model": 1.0, "strength_clip": 1.0}},
 "3": {"class_type": "VAELoader", "inputs": {"vae_name": "vae-ft-mse-840000.safetensors"}},
 "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 1], "text": P}},
 "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 1], "text": N}},
 "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 768, "batch_size": 1}},
 "7": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0], "seed": seed, "steps": 8, "cfg": 1.6, "sampler_name": "lcm", "scheduler": "sgm_uniform", "denoise": 1.0}},
 "8": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["7", 0], "upscale_method": "bislerp", "scale_by": 1.5}},
 "9": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["8", 0], "seed": seed + 1, "steps": 6, "cfg": 1.6, "sampler_name": "lcm", "scheduler": "sgm_uniform", "denoise": 0.45}},
 "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}},
 "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": "portrait"}},
}
req = urllib.request.Request("http://127.0.0.1:8188/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"})
pid = json.load(urllib.request.urlopen(req))["prompt_id"]
t0 = time.time()
while True:
    h = json.load(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{pid}"))
    if pid in h:
        st = h[pid].get("status", {})
        outs = [i["filename"] for o in h[pid]["outputs"].values() for i in o.get("images", [])]
        print(st.get("status_str"), outs, f"{time.time()-t0:.0f}s")
        break
    time.sleep(3)
