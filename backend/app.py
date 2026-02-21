from flask import Flask, send_from_directory, request, jsonify, send_file
import os
import uuid
from pathlib import Path

from services.extract_pdf import extract_pdf_text
from services.extract_docx import extract_docx_text
from services.extract_image import extract_image_text
from services.extract_txt import extract_txt_text
from services.text_cleaner import clean_text
from formatting.formatter import create_docx_from_text
from services.template_engine import replace_placeholders
from services.template_engine import extract_placeholders
from flask_cors import CORS
from services.supabase_client import supabase
import tempfile


app = Flask(__name__, static_folder="../frontend")
CORS(app, origins=["http://localhost:3000"])

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "jpg", "jpeg", "png"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@app.route("/")
def home():
    return send_from_directory("../frontend", "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("../frontend", filename)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# -----------------------------
# PREVIEW ENDPOINT
# -----------------------------
@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "File type not allowed"}), 400

    # File size check
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)

    if size > MAX_FILE_SIZE:
        return jsonify({"error": "File too large"}), 413

    # Save uploaded file
    ext = file.filename.rsplit(".", 1)[1].lower()
    upload_id = str(uuid.uuid4())
    save_path = UPLOAD_DIR / f"{upload_id}.{ext}"
    file.save(save_path)

    # Extract text
    if ext == "pdf":
        raw_text = extract_pdf_text(save_path)
    elif ext == "docx":
        raw_text = extract_docx_text(save_path)
    elif ext in {"jpg", "jpeg", "png"}:
        raw_text = extract_image_text(save_path)
    elif ext == "txt":
        raw_text = extract_txt_text(save_path)
    else:
        return jsonify({"error": "Unsupported file type"}), 400

    cleaned_text = clean_text(raw_text)

    return jsonify({
        "text": cleaned_text
    })


# -----------------------------
# DOWNLOAD FINAL DOCX
# -----------------------------
@app.route("/download", methods=["POST"])
def download():
    data = request.json
    text = data.get("text")

    if not text:
        return jsonify({"error": "No text provided"}), 400

    file_id = str(uuid.uuid4())
    output_file = OUTPUT_DIR / f"{file_id}.docx"

    create_docx_from_text(text, output_file)

    return send_file(
        output_file,
        as_attachment=True,
        download_name="formatted_document.docx"
    )

@app.route("/generate-from-template", methods=["POST"])
def generate_from_template():
    data = request.get_json()

    print("Incoming data:", data)

    if not data:
        return jsonify({"error": "No JSON received"}), 400

    file_path = data.get("file_path")
    fields = data.get("fields")

    print("File path:", file_path)
    print("Fields:", fields)

    if not file_path:
        return jsonify({"error": "file_path missing"}), 400

    if fields is None:
        return jsonify({"error": "fields missing"}), 400

    try:
        # Download template from Supabase
        response = supabase.storage.from_("templates").download(file_path)

        print("Download response:", response)

        if not response:
            return jsonify({"error": "Template download failed"}), 400

        # Save temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as temp:
            temp.write(response)
            temp_template_path = temp.name

        # Generate output
        file_id = str(uuid.uuid4())
        output_file = OUTPUT_DIR / f"{file_id}.docx"

        replace_placeholders(temp_template_path, output_file, fields)

        return send_file(
            output_file,
            as_attachment=True,
            download_name="generated_document.docx"
        )

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


@app.route("/upload-template", methods=["POST"])
def upload_template():
    print("FILES:",request.files)
    if "file" not in request.files:
        print("file missing")
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    print("Filename:", file.filename)

    if not file.filename.lower().endswith(".docx"):
        print("Invalid extension!")
        return jsonify({"error": "Only .docx allowed"}), 400

    ext = file.filename.rsplit(".", 1)[1].lower()

    if ext != "docx":
        return jsonify({"error": "Only .docx allowed"}), 400

    template_id = str(uuid.uuid4())
    save_path = UPLOAD_DIR / f"{template_id}.docx"
    file.save(save_path)

    # Extract placeholders
    placeholders = extract_placeholders(save_path)

    return jsonify({
        "template_id": template_id,
        "placeholders": placeholders
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)