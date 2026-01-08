import os
import uuid
from flask import current_app

ALLOWED_EXTENSIONS = {"mp4", "webm", "mov"}

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

def generate_filename(original_filename):
    ext = original_filename.rsplit(".", 1)[1].lower()
    return f"{uuid.uuid4().hex}.{ext}"

def get_upload_path():
    return current_app.config["UPLOAD_FOLDER"]

def ensure_upload_folder():
    upload_path = get_upload_path()
    os.makedirs(upload_path, exist_ok=True)
