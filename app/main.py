from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from deepface import DeepFace
import os
import shutil
import tempfile
import re

app = FastAPI(title="FaceAuth - Inicio de Sesión Biométrico")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
USERS_DB_DIR = os.path.join(PROJECT_DIR, "users_db")

os.makedirs(USERS_DB_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=TEMPLATES_DIR), name="static")

def sanitizar_usuario(username: str) -> str:
    """Deja solo letras, números, guiones y guiones bajos para evitar rutas inválidas."""
    limpio = re.sub(r"[^a-zA-Z0-9_-]", "", username.strip().lower())
    return limpio

@app.get("/", response_class=HTMLResponse)
async def read_index():
    return FileResponse(os.path.join(TEMPLATES_DIR, "index.html"))

@app.post("/register")
async def register_user(username: str = Form(...), file: UploadFile = File(...)):
    user_clean = sanitizar_usuario(username)
    if not user_clean:
        raise HTTPException(status_code=400, detail="Nombre de usuario inválido.")

    user_img_path = os.path.join(USERS_DB_DIR, f"{user_clean}.jpg")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        DeepFace.extract_faces(img_path=tmp_path, enforce_detection=True)
        shutil.move(tmp_path, user_img_path)
        return {
            "status": "success",
            "message": f"Usuario '{user_clean}' registrado correctamente con su rostro.",
            "username": user_clean
        }
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise HTTPException(
            status_code=400,
            detail="No se detectó un rostro claro. Asegúrate de tener buena iluminación y mirar a la cámara."
        )

@app.post("/login")
async def login_user(username: str = Form(...), file: UploadFile = File(...)):
    user_clean = sanitizar_usuario(username)
    if not user_clean:
        raise HTTPException(status_code=400, detail="Ingresa un nombre de usuario válido.")

    reference_img = os.path.join(USERS_DB_DIR, f"{user_clean}.jpg")
    if not os.path.exists(reference_img):
        raise HTTPException(status_code=404, detail=f"El usuario '{user_clean}' no está registrado.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        shutil.copyfileobj(file.file, tmp)
        attempt_img = tmp.name

    try:
        result = DeepFace.verify(
            img1_path=reference_img,
            img2_path=attempt_img,
            model_name="VGG-Face",
            enforce_detection=True
        )

        verified = bool(result.get("verified", False))
        distance = float(result.get("distance", 1.0))
        threshold = float(result.get("threshold", 0.4))

        return {
            "verified": verified,
            "username": user_clean,
            "distance": round(distance, 4),
            "threshold": round(threshold, 4),
            "model": result.get("model", "VGG-Face"),
            "message": "Acceso concedido. Identidad verificada." if verified else "Acceso denegado. El rostro no coincide."
        }
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="No se detectó un rostro claro en la captura de inicio de sesión."
        )
    finally:
        if os.path.exists(attempt_img):
            os.remove(attempt_img)