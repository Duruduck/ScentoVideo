"""
image_generator.py
이미지 생성 모듈 — 백엔드를 config.IMAGE_BACKEND로 교체 가능
  - "huggingface" : HuggingFace Inference API (무료, 권장 시작점)
  - "local_sd"    : 로컬 Stable Diffusion WebUI API (GPU 있을 때)
  - "replicate"   : Replicate API (컷당 약 $0.003, 고품질)
"""
import io
import os
import time
import requests
from PIL import Image
from config import HUGGINGFACE_API_KEY, HF_IMAGE_MODEL, LOCAL_SD_URL, IMAGE_BACKEND, VIDEO_WIDTH, VIDEO_HEIGHT


def _postprocess(img, save_path):
    """9:16 세로 비율로 크롭/패딩 후 저장"""
    target_ratio = VIDEO_HEIGHT / VIDEO_WIDTH
    w, h = img.size
    if h / w < target_ratio:
        new_h = int(w * target_ratio)
        padded = Image.new("RGB", (w, new_h), (0, 0, 0))
        padded.paste(img, (0, (new_h - h) // 2))
        img = padded
    elif h / w > target_ratio:
        new_w = int(h / target_ratio)
        img = img.crop(((w - new_w) // 2, 0, (w - new_w) // 2 + new_w, h))
    img.resize((VIDEO_WIDTH, VIDEO_HEIGHT), Image.LANCZOS).save(save_path, "PNG")
    return save_path


def _generate_huggingface(prompt, negative_prompt, seed):
    """HuggingFace Inference API (무료 티어)"""
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    payload = {"inputs": prompt, "parameters": {
        "negative_prompt": negative_prompt, "seed": seed,
        "num_inference_steps": 4, "guidance_scale": 0,
        "width": 768, "height": 1344,
    }}
    for attempt in range(3):
        resp = requests.post(f"https://api-inference.huggingface.co/models/{HF_IMAGE_MODEL}",
                             headers=headers, json=payload, timeout=120)
        if resp.status_code == 503:
            time.sleep(20 * (attempt + 1)); continue
        if resp.status_code == 429:
            print("   ⚠️  HF 무료 한도 초과. 60초 대기..."); time.sleep(60); continue
        resp.raise_for_status()
        return Image.open(io.BytesIO(resp.content))
    raise RuntimeError("HuggingFace API 반복 실패")


def _generate_local_sd(prompt, negative_prompt, seed):
    """AUTOMATIC1111 WebUI API (로컬 SD)"""
    import base64
    payload = {"prompt": prompt, "negative_prompt": negative_prompt, "seed": seed,
               "steps": 20, "cfg_scale": 7, "width": 768, "height": 1344, "sampler_name": "DPM++ 2M Karras"}
    resp = requests.post(f"{LOCAL_SD_URL}/sdapi/v1/txt2img", json=payload, timeout=300)
    resp.raise_for_status()
    return Image.open(io.BytesIO(base64.b64decode(resp.json()["images"][0])))


def _generate_replicate(prompt, negative_prompt, seed):
    """Replicate API — FLUX.1-schnell ($0.003/컷)"""
    try:
        import replicate
    except ImportError:
        raise ImportError("pip install replicate 후 사용 가능")
    output = replicate.run("black-forest-labs/flux-schnell",
        input={"prompt": prompt, "seed": seed, "num_outputs": 1, "aspect_ratio": "9:16", "output_format": "png"})
    return Image.open(io.BytesIO(requests.get(output[0], timeout=60).content))


def generate_image(prompt, negative_prompt="worst quality, low quality, blurry, deformed",
                   seed=42, save_path="output.png", backend=None):
    """이미지 생성 후 9:16 변환하여 저장"""
    backend = backend or IMAGE_BACKEND
    print(f"   🎨 [{backend}] 이미지 생성 중...")
    if backend == "huggingface":
        img = _generate_huggingface(prompt, negative_prompt, seed)
    elif backend == "local_sd":
        img = _generate_local_sd(prompt, negative_prompt, seed)
    elif backend == "replicate":
        img = _generate_replicate(prompt, negative_prompt, seed)
    else:
        raise ValueError(f"알 수 없는 백엔드: {backend}")
    os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
    return _postprocess(img, save_path)


def generate_all_images(scene_data, output_dir, base_seed=1000):
    """
    씬 데이터의 전체 컷 이미지 생성
    - region_prompts 있는 컷 → ComfyUI Regional Prompter
    - 나머지 → IMAGE_BACKEND 사용
    """
    comfyui_ok = False
    if any(c.get("region_prompts") for c in scene_data["cuts"]):
        try:
            from modules.comfyui_regional import is_comfyui_available
            comfyui_ok = is_comfyui_available()
            print("✅ ComfyUI 연결됨" if comfyui_ok else "⚠️  ComfyUI 미연결 — 폴백 사용")
        except ImportError:
            pass

    os.makedirs(output_dir, exist_ok=True)
    paths = []
    total = len(scene_data["cuts"])

    for cut in scene_data["cuts"]:
        cid = cut["cut_id"]
        save_path = os.path.join(output_dir, f"cut_{cid:02d}.png")
        region_prompts = cut.get("region_prompts")

        if region_prompts and comfyui_ok:
            print(f"\n👥 컷 {cid}/{total} — Regional Prompter [{cut.get('layout')}]")
            _generate_regional_cut(cut, save_path, base_seed)
        else:
            mode = "단독" if not region_prompts else "폴백(ComfyUI 없음)"
            print(f"\n👤 컷 {cid}/{total} — {mode}")
            generate_image(prompt=cut["image_prompt"],
                           negative_prompt=cut.get("image_negative_prompt", ""),
                           seed=base_seed, save_path=save_path)
        paths.append(save_path)

    print(f"\n✅ 전체 이미지 생성 완료: {total}컷")
    return paths


def _generate_regional_cut(cut, save_path, seed):
    """Regional Prompter로 다중 캐릭터 컷 생성"""
    from modules.comfyui_regional import generate_regional, generate_over_the_shoulder
    region = cut["region_prompts"]
    layout = cut.get("layout", "side_by_side")
    neg = cut.get("image_negative_prompt", "worst quality, low quality, blurry, deformed, extra limbs")
    base = cut.get("mood", "dramatic lighting") + ", anime style, masterpiece, best quality"
    if layout == "over_the_shoulder":
        generate_over_the_shoulder(region.get("left", ""), region.get("right", ""),
                                   base_prompt=base, negative_prompt=neg, seed=seed, save_path=save_path)
    else:
        chars = cut.get("characters_in_frame", [])
        generate_regional(region.get("left", ""), region.get("right", ""),
                          base_prompt=base, negative_prompt=neg, seed=seed,
                          split_ratio="1,1" if len(chars) != 3 else "1,1,1", save_path=save_path)
