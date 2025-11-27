from flask import Flask, send_from_directory,request, jsonify
import os
import uuid
from pathlib import Path
from services.extract_pdf import extract_pdf_text
from services.extract_docx import extract_docx_text
from services.extract_image import extract_image_text
from services.extract_txt import extract_txt_text

app = Flask(__name__, static_folder="../frontend")

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Allowed file types
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "jpg", "jpeg", "png"}

# Maximum file size (5 MB example)
MAX_FILE_SIZE = 5 * 1024 * 1024  

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory("../frontend", filename)


@app.route("/")
def home():
    return send_from_directory("../frontend", "index.html")
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "File type not allowed"}), 400

    # Check file size
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)

    if size > MAX_FILE_SIZE:
        return jsonify({"error": "File too large"}), 413

    # Create unique filename
    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4()}.{ext}"

    save_path = UPLOAD_DIR / unique_name
    file.save(save_path)
    if ext == "pdf":
        text = extract_pdf_text(save_path)

    elif ext == "docx":
        text = extract_docx_text(save_path)

    elif ext in ["jpg", "jpeg", "png"]:
        text = extract_image_text(save_path)

    elif ext == "txt":
        text = extract_txt_text(save_path)

    return jsonify({
    "text": text,
    "file_id": unique_name,
    "message": "Extraction successful"
    })

if __name__ == "__main__":
    app.run(debug=True,port=5000)