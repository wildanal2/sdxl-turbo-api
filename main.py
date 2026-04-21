"""
SDXL Turbo Image Generation API
Local SDXL Turbo deployment with FastAPI
"""

import os
import io
import gc
import base64
import time
import threading
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

import uvicorn
import torch
from diffusers import AutoPipelineForText2Image
from dotenv import load_dotenv

load_dotenv()

# --- SETUP FASTAPI ---
app = FastAPI(
    title="SDXL Turbo API",
    description="Text-to-Image generation API using Stable Diffusion XL Turbo - compatible with OpenAI DALL-E format",
    version="1.0.0"
)

# --- INIT MODEL ---
os.makedirs("./models", exist_ok=True)
print("Memuat model SDXL Turbo... (Ini mungkin memakan waktu beberapa saat)")
print("=" * 60)
device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Device detected: {device.upper()}")

pipe = AutoPipelineForText2Image.from_pretrained(
    "stabilityai/sdxl-turbo", cache_dir="./models",
    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
    variant="fp16" if device == "cuda" else None
)
pipe.to(device)
print(f"✅ Model berhasil dimuat di device: {device.upper()}")

# --- SCHEMAS ---
class GenerateRequest(BaseModel):
    prompt: str = Field(
        "A futuristic creative city in Indonesia, highly detailed, neon lights",
        description="Teks deskripsi gambar yang ingin dibuat"
    )
    n: int = Field(1, description="Jumlah gambar yang di-generate", le=4)
    size: str = Field("512x512", description="Resolusi gambar (lebar x tinggi)")
    response_format: str = Field("b64_json", description="Format balasan: 'b64_json'")
    num_inference_steps: int = Field(1, description="Jumlah step inference (SDXL Turbo cukup 1-4)")
    guidance_scale: float = Field(0.0, description="Guidance scale (SDXL Turbo optimal di 0.0)")

class ImageResponseData(BaseModel):
    b64_json: Optional[str] = None
    seed: Optional[int] = None

class GenerateResponse(BaseModel):
    created: int
    data: List[ImageResponseData]

# --- ENDPOINT ---
@app.post("/v1/images/generations", response_model=GenerateResponse)
def generate_image(req: GenerateRequest):
    try:
        images_data = []
        width, height = map(int, req.size.split("x"))

        for _ in range(req.n):
            seed = torch.randint(0, 2**32 - 1, (1,)).item()
            generator = torch.Generator(device=device).manual_seed(seed)

            with torch.no_grad():
                image = pipe(
                    prompt=req.prompt,
                    num_inference_steps=req.num_inference_steps,
                    guidance_scale=req.guidance_scale,
                    width=width,
                    height=height,
                    generator=generator
                ).images[0]

            if device == "mps":
                torch.mps.empty_cache()
            gc.collect()

            if req.response_format == "b64_json":
                memory_stream = io.BytesIO()
                image.save(memory_stream, format="PNG")
                img_str = base64.b64encode(memory_stream.getvalue()).decode("utf-8")
                images_data.append(ImageResponseData(b64_json=img_str, seed=seed))
            else:
                raise HTTPException(status_code=400, detail="Saat ini hanya format 'b64_json' yang didukung.")

        return GenerateResponse(created=int(time.time()), data=images_data)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- RUNNER ---
def run_server():
    uvicorn.run(app, host="0.0.0.0", port=17999, log_level="error")

if __name__ == "__main__":
    print("🚀 API berjalan di http://localhost:17999")
    print("📖 API Docs di http://localhost:17999/docs")
    print("")
    print(" Untuk tunnel publik, jalankan di terminal lain:")
    print("   ngrok http 17999")
    print("=" * 60)

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...")