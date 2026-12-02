#!/usr/bin/env python
"""
SeedVR2 smoke test for a running ComfyUI server.

Generates a tiny synthetic clip, pushes it through the *native* SeedVR2 video
upscale pipeline (same node graph as the official template), and reports the
output resolution. Use it to verify that an install actually works.

    python smoke_test_seedvr2.py --input-dir "G:\\ComfyUI\\input" --width 720 --height 1280

Requires the server to be running and its python deps available
(`av`, `numpy` are part of the ComfyUI venv).
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

UNET = "seedvr2_3b_int8_convrot.safetensors"
VAE = "seedvr2_ema_vae_fp16.safetensors"


def api(base, path, data=None):
    req = urllib.request.Request(
        base + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=300))


def make_clip(path, w, h, n, fps=8):
    import av
    import numpy as np

    container = av.open(path, mode="w")
    st = container.add_stream("libx264", rate=fps)
    st.width, st.height, st.pix_fmt = w, h, "yuv420p"
    st.bit_rate = 4_000_000
    yy, xx = np.mgrid[0:h, 0:w]
    for i in range(n):
        r = ((xx - w / 2) ** 2 + (yy - (40 + i * 12)) ** 2) ** 0.5
        arr = np.zeros((h, w, 3), dtype="uint8")
        arr[..., 0] = np.clip(255 - r * 0.5, 0, 255)
        arr[..., 1] = np.clip(60 + i * 18, 0, 255)
        arr[..., 2] = np.clip(r * 0.7, 0, 255)
        frame = av.VideoFrame.from_ndarray(arr, format="rgb24")
        for pkt in st.encode(frame):
            container.mux(pkt)
    for pkt in st.encode():
        container.mux(pkt)
    container.close()


def build_prompt(clip, scale):
    return {
        "1": {"class_type": "LoadVideo", "inputs": {"file": clip}},
        "2": {"class_type": "GetVideoComponents", "inputs": {"video": ["1", 0]}},
        "3": {"class_type": "ImageScaleBy", "inputs": {"image": ["2", 0], "upscale_method": "lanczos", "scale_by": scale}},
        "4": {"class_type": "SeedVR2Preprocess", "inputs": {"resized_images": ["3", 0]}},
        "5": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "6": {"class_type": "VAEEncode", "inputs": {"pixels": ["4", 0], "vae": ["5", 0]}},
        "7": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
        "8": {"class_type": "SeedVR2TemporalChunk", "inputs": {"latent": ["6", 0], "temporal_overlap": 0, "chunking_mode": "auto"}},
        "9": {"class_type": "SeedVR2Conditioning", "inputs": {"model": ["7", 0], "vae_conditioning": ["8", 0]}},
        "10": {"class_type": "KSampler", "inputs": {
            "model": ["7", 0], "seed": 1, "steps": 1, "cfg": 1.0,
            "sampler_name": "euler", "scheduler": "simple",
            "positive": ["9", 0], "negative": ["9", 1],
            "latent_image": ["8", 0], "denoise": 1.0}},
        "11": {"class_type": "SeedVR2TemporalMerge", "inputs": {"latents": ["10", 0], "temporal_overlap": ["8", 1]}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["5", 0]}},
        "13": {"class_type": "SeedVR2PostProcessing", "inputs": {
            "images": ["12", 0], "original_resized_images": ["3", 0], "color_correction_method": "lab"}},
        "15": {"class_type": "CreateVideo", "inputs": {"images": ["13", 0], "fps": 8, "audio": ["2", 1]}},
        "16": {"class_type": "SaveVideo", "inputs": {
            "video": ["15", 0], "filename_prefix": "seedvr2_smoketest/upscaled", "format": "auto"}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="http://127.0.0.1:8188")
    ap.add_argument("--input-dir", default=r"G:\ComfyUI\input")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--frames", type=int, default=9, help="use 4n+1 (e.g. 9, 13)")
    ap.add_argument("--fps", type=int, default=8)
    ap.add_argument("--scale", type=float, default=1.5)
    ap.add_argument("--timeout", type=int, default=1800)
    args = ap.parse_args()

    os.makedirs(args.input_dir, exist_ok=True)
    clip = "seedvr2_smoketest_in.mp4"
    clip_path = os.path.join(args.input_dir, clip)
    if not os.path.exists(clip_path):
        make_clip(clip_path, args.width, args.height, args.frames, args.fps)
    print(f"[i] clip {args.width}x{args.height} x{args.frames}f -> x{args.scale}")

    try:
        res = api(args.host, "/prompt", {"prompt": build_prompt(clip, args.scale), "client_id": "smoketest"})
    except urllib.error.HTTPError as e:
        print("[X] /prompt rejected:", e.code)
        print(e.read().decode(errors="replace")[:3000])
        return 1

    pid = res["prompt_id"]
    print("[i] prompt_id", pid)
    t0 = time.time()
    while time.time() - t0 < args.timeout:
        hist = api(args.host, f"/history/{pid}")
        if pid in hist:
            st = hist[pid].get("status", {})
            print(f"[i] {st.get('status_str')} completed={st.get('completed')} in {time.time()-t0:.1f}s")
            for node, out in hist[pid].get("outputs", {}).items():
                for it in (out.get("images") or []):
                    m = it.get("metadata") or {}
                    print(f"    node {node}: {m.get('width')}x{m.get('height')} "
                          f"{it.get('filename')} {it.get('subfolder')}")
            return 0 if st.get("completed") else 1
        time.sleep(5)
    print("[X] timeout")
    return 2


if __name__ == "__main__":
    sys.exit(main())
