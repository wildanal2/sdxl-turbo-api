# SDXL Turbo API

<!-- Banner -->
<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.115.0-green.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/Model-SDXL%20Turbo-ff69b4.svg" alt="Model">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

<p align="center">
  <strong>REST API untuk Text-to-Image generation</strong><br>
  Menggunakan Stable Diffusion XL Turbo dengan interface mirip OpenAI DALL-E
</p>

---

<!-- Feature Overview with Images -->
<p align="center">
  <img src="assets/example-1.png" alt="Example 1" width="300"/>
  <img src="assets/example-2.png" alt="Example 2" width="300"/>
  <img src="assets/example-3.png" alt="Example 3" width="300"/>
</p>

<p align="center">
  <em>Contoh hasil generasi API (dari kiri: futuristic city, Japanese temple, astronaut)</em>
</p>

---

## Fitur

- Text-to-Image generation via REST API
- Compatible dengan format API OpenAI DALL-E
- Support GPU (CUDA/MPS) dan CPU
- Docker-ready untuk deployment mudah
- Accelerated inference (1-4 steps saja!)

---

## Prasyarat

| Komponen | Kebutuhan |
|----------|-----------|
| **GPU** | NVIDIA dengan CUDA, atau Apple Silicon (MPS), atau CPU |
| **RAM** | Minimal 8GB |
| **Disk** | ~10GB untuk model + dependencies |
| **Python** | 3.10+ (atau Docker untuk container deployment) |

---

## Cara Install & Jalankan

### Opsi 1: Local (Tanpa Docker)

**1. Clone & masuk ke direktori**

```bash
cd /path/to/sdxl-turbo-api
```

**2. Setup environment & install dependencies**

```bash
make setup
```

**3. Edit environment variables**

```bash
cp .env.example .env
nano .env  # opsional, hanya kalau mau pakai ngrok tunnel
```

**4. Jalankan API**

```bash
make run
```

Akan muncul output seperti:

```
Memuat model SDXL Turbo... (Ini mungkin memakan waktu beberapa saat)
============================================================
Device detected: CUDA
✅ Model berhasil dimuat di device: CUDA
🚀 API berjalan di http://localhost:17999
📖 API Docs di http://localhost:17999/docs

 Untuk tunnel publik, jalankan di terminal lain:
   ngrok http 17999
============================================================
```

CATATAN: Jika menggunakan Apple Silicon (MPS), akan显示 "MPS" bukan "CUDA".

---

### Opsi 2: Docker

**1. Build & jalankan container**

```bash
docker compose up -d --build
```

**Untuk NVIDIA GPU**, uncomment bagian `deploy` di `docker-compose.yml`.

**2. Cek status**

```bash
docker logs -f sdxl-turbo-api
```

---

## Available Commands

| Command | Fungsi |
|---------|--------|
| `make setup` | Buat virtual environment + install dependencies |
| `make install` | Install dependencies saja |
| `make dev` | Run development server |
| `make run` | Run production server |
| `make clean` | Hapus venv dan cache files |
| `make help` | Tampilkan help message |

---

## Penggunaan API

API berjalan di `http://localhost:17999` (atau `http://<server-ip>:17999` untuk remote).

### Endpoint

```
POST /v1/images/generations
```

### Contoh Request (cURL)

```bash
curl -X POST http://localhost:17999/v1/images/generations \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A futuristic creative city in Indonesia, highly detailed, neon lights",
    "n": 1,
    "size": "512x512",
    "response_format": "b64_json",
    "num_inference_steps": 1,
    "guidance_scale": 0.0
  }'
```

### Contoh Response

```json
{
  "created": 1713694200,
  "data": [
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAAAgAAAAIgCAYAAAAucMoRAAAACXBIWXMAAA7DAAAOwwHHb6...",
      "seed": 1234567890
    }
  ]
}
```

### Decode Base64 ke File Gambar

```bash
# Ambil b64_json dari response, simpan ke file
echo "iVBORw0KGgoAAAANSUhEUgAAAg..." | base64 -d > output.png
```

Atau dengan Python:

```python
import base64
import requests

# Generate gambar
response = requests.post("http://localhost:17999/v1/images/generations", json={
    "prompt": "A futuristic creative city in Indonesia"
})
data = response.json()

# Decode dan simpan
img_data = base64.b64decode(data["data"][0]["b64_json"])
with open("output.png", "wb") as f:
    f.write(img_data)
print(f"Gambar disimpan sebagai output.png (seed: {data['data'][0]['seed']})")
```

---

## Parameter API

| Parameter | Tipe | Default | Deskripsi |
|-----------|------|---------|-----------|
| `prompt` | string | (required) | Deskripsi teks untuk generate gambar |
| `n` | integer | 1 | Jumlah gambar (max: 4) |
| `size` | string | "512x512" | Resolusi: "512x512", "768x768", "1024x1024" |
| `response_format` | string | "b64_json" | Format output (saat ini hanya `b64_json`) |
| `num_inference_steps` | integer | 1 | Jumlah step inference (1-4 optimal untuk SDXL Turbo) |
| `guidance_scale` | float | 0.0 | Guidance scale (0.0 = tanpa guidance) |

---

## Contoh Hasil

| Prompt | Resolusi | Steps | Estimasi Waktu |
|--------|----------|-------|----------------|
| "A futuristic creative city in Indonesia, neon lights" | 512x512 | 1 | ~2-5 detik (GPU) |
| "A serene Japanese temple, cherry blossoms, sunset" | 768x768 | 2 | ~3-7 detik (GPU) |
| "An astronaut floating in space, Earth background" | 1024x1024 | 2 | ~5-10 detik (GPU) |
| "A fantasy dragon on a mountain peak, detailed" | 512x512 | 1 | ~2-5 detik (GPU) |

---

## API Documentation (Interactive)

Buka browser ke:

- **Swagger UI**: http://localhost:17999/docs
- **ReDoc**: http://localhost:17999/redoc

---

## Deployment ke Server Publik

### Pakai Ngrok (Local)

Jalankan ngrok di terminal lain:

```bash
ngrok http 17999
```

Output ngrok:

```
Session Status                online
Account                       your@email.com
Forwarding                    https://abc123.ngrok.io -> http://localhost:17999
```

API bisa diakses dari `https://abc123.ngrok.io/v1/images/generations`.

### Pakai Server Cloud (VPS/Dedicated)

```bash
# SSH ke server
ssh user@your-server-ip

# Clone repo
git clone https://github.com/wildanal2/sdxl-turbo-api.git
cd sdxl-turbo-api

# Setup & jalankan
make setup
make run
```

Atau dengan Docker:

```bash
docker compose up -d
docker logs -f sdxl-turbo-api
```

---

## Troubleshooting

### Model tidak download?
```bash
# Hapus cache corrupt
rm -rf ./models/
make install
make run
```

### Error CUDA out of memory?
```bash
# Kurangi resolusi: gunakan "512x512" instead of "1024x1024"
```

### Docker container berhenti?
```bash
docker logs sdxl-turbo-api
docker run --rm -it sdxl-turbo-api /bin/bash
```

---

## Struktur Project

```
sdxl-turbo-api/
├── main.py              # FastAPI application & model loading
├── Makefile            # CLI commands untuk development
├── requirements.txt    # Python dependencies
├── .env.example        # Contoh environment variables
├── Dockerfile          # Docker image definition
├── docker-compose.yml  # Docker Compose untuk deployment
├── assets/             # Folder contoh gambar hasil generation
└── models/             # Cache directory untuk model (gitignore)
```

---

## Lisensi

MIT License - bebas digunakan untuk project pribadi maupun komersial.

---

## Credit

- Model: [Stable Diffusion XL Turbo](https://huggingface.co/stabilityai/sdxl-turbo) oleh Stability AI
- Framework: [FastAPI](https://fastapi.tiangolo.com/) & [Diffusers](https://huggingface.co/docs/diffusers)
