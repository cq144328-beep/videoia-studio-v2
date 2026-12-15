import uuid, textwrap
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, concatenate_videoclips

BASE = Path(__file__).parent
OUT = BASE / "generated"
OUT.mkdir(exist_ok=True)
app = FastAPI(title="VideoIA Studio API", version="1.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class VideoRequest(BaseModel):
    idea: str = Field(min_length=3, max_length=500)
    duration: int = Field(default=15, ge=5, le=120)
    format: str = "vertical"

@app.get("/", include_in_schema=False)
def home():
    page = BASE / "index.html"
    if not page.exists():
        return {"app": "VideoIA Studio", "status": "online", "docs": "/docs"}
    return FileResponse(page, media_type="text/html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/generate")
def generate(req: VideoRequest):
    if req.format == "square":
        width, height = 720, 720
    elif req.format == "horizontal":
        width, height = 1280, 720
    else:
        width, height = 720, 1280
    scenes = [req.idea.strip(), "Una historia creada con VideoIA Studio", "¡Gracias por mirar!"]
    clips, image_paths = [], []
    video = None
    try:
        for i, sentence in enumerate(scenes):
            img = Image.new("RGB", (width, height), (18 + i*12, 30 + i*8, 58 + i*10))
            draw = ImageDraw.Draw(img)
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(24, width//18))
            except Exception:
                font = ImageFont.load_default()
            lines = textwrap.wrap(sentence, width=24 if width <= height else 38)
            line_h = max(36, width//16)
            y = (height - len(lines)*line_h)//2
            for line in lines:
                box = draw.textbbox((0, 0), line, font=font)
                x = (width - (box[2]-box[0]))//2
                draw.text((x, y), line, fill="white", font=font)
                y += line_h
            image_path = OUT / f"{uuid.uuid4().hex}.png"
            img.save(image_path)
            image_paths.append(image_path)
            clips.append(ImageClip(str(image_path)).with_duration(req.duration/len(scenes)))
        video = concatenate_videoclips(clips, method="compose")
        video_id = uuid.uuid4().hex
        target = OUT / f"{video_id}.mp4"
        video.write_videofile(str(target), fps=24, codec="libx264", audio=False, logger=None)
        return {"status": "completed", "video_id": video_id, "download_url": f"/api/download/{video_id}", "duration": req.duration, "format": req.format, "note": "MP4 de escenas gráficas; no es animación generativa IA y no contiene audio."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"No se pudo generar el video: {e}")
    finally:
        if video is not None:
            video.close()
        for clip in clips:
            try: clip.close()
            except Exception: pass
        for image_path in image_paths:
            try: image_path.unlink(missing_ok=True)
            except Exception: pass

@app.get("/api/download/{video_id}")
def download(video_id: str):
    if not video_id.isalnum():
        raise HTTPException(status_code=400, detail="Identificador inválido")
    path = OUT / f"{video_id}.mp4"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Video no encontrado; genera uno nuevo")
    return FileResponse(path, media_type="video/mp4", filename=f"videoia-{video_id}.mp4")
