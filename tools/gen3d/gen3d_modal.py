"""Modal side of gen3d: image -> TRELLIS.2 (microsoft/TRELLIS.2-4B, MIT) -> normalised GLB (no preview rendering on Modal).

Image recipe copied from the official HF Space (huggingface.co/spaces/microsoft/TRELLIS.2):
torch 2.11 / cu130 / py3.12 and its prebuilt CUDA-extension wheels. Those wheels are built
for sm_120 only, hence GPU = RTX PRO 6000 (Blackwell). Weights live on a Volume, filled once
by the CPU-only `prefetch` function. Gated deps are swapped for open ones:
  DINOv3 encoder  facebook/dinov3-vitl16-pretrain-lvd1689m -> camenduru mirror (same weights)
  background cut  briaai/RMBG-2.0 (CC BY-NC, gated)         -> ZhengPeng7/BiRefNet (MIT)
"""
from __future__ import annotations

import io
import json
import os
import time

import modal

APP_NAME = "wander-gen3d"
GPU = "RTX-PRO-6000"
GPU_USD_PER_S = 0.000942  # modal.com/pricing, 2026-12-28
SPACE_WHL = "https://github.com/LDYang694/Storages/releases/download/rtxpro6000"
MODEL_DIR = "/models/TRELLIS.2-4B"
# Fan-out width, fixed at deploy time: GEN3D_MAX_CONTAINERS=4 modal deploy gen3d_modal.py
MAX_CONTAINERS = int(os.environ.get("GEN3D_MAX_CONTAINERS", "1"))

image = (
    modal.Image.from_registry("python:3.12-slim-trixie")  # trixie: libstdc++ with CXXABI_1.3.15 for cumesh
    .apt_install("git", "gcc", "libc6-dev", "libgl1", "libglib2.0-0", "fonts-dejavu-core")
    .pip_install(
        "torch==2.11.0", "torchvision==0.26.0", "triton==3.6.0",
        extra_index_url="https://download.pytorch.org/whl/cu130",
    )
    .pip_install(
        "pillow==12.0.0", "imageio==2.37.2", "tqdm==4.67.1", "easydict==1.13",
        "opencv-python-headless==4.12.0.88", "trimesh==4.10.1", "transformers==4.57.3",
        "zstandard==0.25.0", "kornia==0.8.2", "timm==1.0.22", "huggingface_hub", "einops",
        "git+https://github.com/EasternJournalist/utils3d.git@9a4eb15e4021b67b12c460c7057d642626897ec8",
        "https://github.com/adithyaxx/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3+cu13torch2.11cxx11abiTRUE-cp312-cp312-linux_x86_64.whl",
        f"{SPACE_WHL}/flex_gemm-1.0.0%2Btorch2.11.0.cu130-cp312-cp312-linux_x86_64.whl",
        f"{SPACE_WHL}/nvdiffrast-0.4.0%2Btorch2.11.0.cu130-cp312-cp312-linux_x86_64.whl",
        f"{SPACE_WHL}/nvdiffrec_render-0.0.0%2Btorch2.11.0.cu130-cp312-cp312-linux_x86_64.whl",
        f"{SPACE_WHL}/cumesh-0.0.1%2Btorch2.11.0.cu130-cp312-cp312-linux_x86_64.whl",
        f"{SPACE_WHL}/o_voxel-0.0.1%2Btorch2.11.0.cu130-cp312-cp312-linux_x86_64.whl",
        "fast-simplification",
    )
    .env({
        "HF_HOME": "/models/hf", "PYTHONPATH": "/opt/space",
        "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True", "ATTN_BACKEND": "flash_attn",
        "FLEX_GEMM_AUTOTUNE_CACHE_PATH": "/opt/space/autotune_cache.json",
        "OPENCV_IO_ENABLE_OPENEXR": "1",
        "TRITON_CACHE_DIR": "/models/triton-cache",  # JIT kernels survive cold starts
    })
    .add_local_dir("/data/tmp/wander-b-gen3d/ref/space/trellis2", "/opt/space/trellis2", copy=True)
    .add_local_file("/data/tmp/wander-b-gen3d/ref/space/autotune_cache.json", "/opt/space/autotune_cache.json", copy=True)
)

app = modal.App(APP_NAME)
models_vol = modal.Volume.from_name(f"{APP_NAME}-models", create_if_missing=True)


@app.function(image=image, volumes={"/models": models_vol}, timeout=1800, cpu=4, memory=8192)
def prefetch():
    """CPU-only: download weights onto the Volume and point pipeline.json at open deps."""
    from huggingface_hub import hf_hub_download, snapshot_download
    snapshot_download("microsoft/TRELLIS.2-4B", local_dir=MODEL_DIR,
                      allow_patterns=["pipeline.json", "ckpts/*dec*", "ckpts/*flow*"])
    for f in ("ckpts/ss_dec_conv3d_16l8_fp16.json", "ckpts/ss_dec_conv3d_16l8_fp16.safetensors"):
        hf_hub_download("microsoft/TRELLIS-image-large", f)
    snapshot_download("camenduru/dinov3-vitl16-pretrain-lvd1689m")
    snapshot_download("ZhengPeng7/BiRefNet")
    p = f"{MODEL_DIR}/pipeline.json"
    cfg = json.load(open(p))
    cfg["args"]["image_cond_model"]["args"]["model_name"] = "camenduru/dinov3-vitl16-pretrain-lvd1689m"
    cfg["args"]["rembg_model"]["args"]["model_name"] = "ZhengPeng7/BiRefNet"
    json.dump(cfg, open(p, "w"), indent=1)
    models_vol.commit()
    import subprocess
    return subprocess.run(["du", "-sh", "/models/hf", MODEL_DIR], capture_output=True, text=True).stdout


def normalise(mesh, size_m, max_tris: int):
    """Base at y=0, footprint centred on x=z=0, one uniform scale so the model's largest
    dimension equals the largest of the target [w, d, h] (metres; w=x, d=z, h=y)."""
    import numpy as np
    if len(mesh.faces) > max_tris:  # to_glb's simplify usually lands under target already
        mesh = mesh.simplify_quadric_decimation(face_count=max_tris)
    v = mesh.vertices
    lo, hi = v.min(0), v.max(0)
    s = max(size_m) / float((hi - lo).max())
    mesh.vertices = (v - np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])) * s
    return mesh


@app.cls(image=image, gpu=GPU, volumes={"/models": models_vol}, timeout=900,
         scaledown_window=20, max_containers=MAX_CONTAINERS, memory=32768)
class Gen3D:
    @modal.enter()
    def load(self):
        self.t_start = time.time()
        import torch
        from trellis2.pipelines import Trellis2ImageTo3DPipeline
        assert torch.cuda.is_available()
        self.pipe = Trellis2ImageTo3DPipeline.from_pretrained(MODEL_DIR)
        self.pipe.low_vram = False
        self.pipe.cuda()
        self.load_s = time.time() - self.t_start
        self.n_calls = 0
        print(f"loaded in {self.load_s:.1f}s on {torch.cuda.get_device_name()}")

    @modal.exit()
    def save_cache(self):
        models_vol.commit()  # persist new Triton kernels

    @modal.method()
    def generate(self, name: str, image_png: bytes, size_m: list, seed: int = 42,
                 pipeline_type: str = "1024_cascade", max_tris: int = 30000, tex: int = 2048) -> dict:
        import torch
        import o_voxel
        import trimesh
        from PIL import Image

        t0 = time.time()
        cold = self.n_calls == 0
        self.n_calls += 1
        img = Image.open(io.BytesIO(image_png))
        prep = self.pipe.preprocess_image(img)
        t1 = time.time()
        mesh = self.pipe.run(prep, seed=seed, preprocess_image=False, pipeline_type=pipeline_type)[0]
        torch.cuda.synchronize()
        t2 = time.time()
        mesh.simplify(16777216)
        glb = o_voxel.postprocess.to_glb(
            vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs, coords=mesh.coords,
            attr_layout=self.pipe.pbr_attr_layout, grid_size=round(1 / mesh.voxel_size),
            aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]], decimation_target=int(max_tris * 0.95),
            texture_size=tex, remesh=True, remesh_band=1, remesh_project=0)
        glb = normalise(glb, size_m, max_tris)
        buf = io.BytesIO()
        glb.export(buf, file_type="glb", extension_webp=True)
        glb_bytes = buf.getvalue()
        t3 = time.time()
        reloaded = trimesh.load(io.BytesIO(glb_bytes), file_type="glb", force="mesh")
        pbuf2 = io.BytesIO()
        prep.save(pbuf2, format="PNG")
        t4 = time.time()
        b = reloaded.bounds
        call_s = t4 - t0
        gpu_s = call_s + (self.load_s if cold else 0.0)
        got = (b[1] - b[0]).tolist()
        res_whd = [got[0], got[2], got[1]]  # x=width, z=depth, y=height
        ratio = [r / t for r, t in zip(res_whd, size_m)]
        meta = {
            "result_size_m": [round(x, 3) for x in res_whd], "ratio_whd": [round(x, 2) for x in ratio],
            "axes_off_30pct": [n for n, r in zip("whd", ratio) if abs(r - 1) > 0.3],
            "name": name, "target_size_m": size_m, "seed": seed, "pipeline_type": pipeline_type,
            "bbox_m": {"min": b[0].round(3).tolist(), "max": b[1].round(3).tolist(),
                       "size": (b[1] - b[0]).round(3).tolist()},
            "triangles": int(len(reloaded.faces)), "glb_bytes": len(glb_bytes), "texture_size": tex,
            "cold_start": cold, "load_s": round(self.load_s, 1) if cold else 0.0,
            "timing_s": {"preprocess": round(t1 - t0, 1), "generate": round(t2 - t1, 1),
                         "export": round(t3 - t2, 1), "verify": round(t4 - t3, 1)},
            "gpu_seconds": round(gpu_s, 1), "est_cost_usd": round(gpu_s * GPU_USD_PER_S, 4),
            "gpu": torch.cuda.get_device_name(),
            "axes": "glTF Y-up; base at y=0, centred on x=z=0", "front_faces": "+Z (Godot MODEL_FRONT); held for all 10 spike assets",
            "cost_note": "gpu_seconds = in-function time (+ model load if cold); excludes container boot and idle scaledown",
        }
        torch.cuda.empty_cache()
        return {"meta": meta, "glb": glb_bytes, "input_cut": pbuf2.getvalue()}


@app.function(image=image, gpu=GPU, timeout=300, max_containers=1)
def smoke():
    import subprocess
    import torch
    out = subprocess.run(["nvidia-smi"], capture_output=True, text=True).stdout
    import flash_attn, cumesh, o_voxel, flex_gemm, nvdiffrast.torch  # noqa: F401
    return out + f"\ntorch {torch.__version__} cuda {torch.version.cuda} ok={torch.cuda.is_available()}"
