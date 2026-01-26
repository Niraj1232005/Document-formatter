from flask import send_file
from flask import Flask, send_from_directory, request, jsonify
import os
import uuid
from pathlib import Path

from services.extract_pdf import extract_pdf_text
from services.extract_docx import extract_docx_text
from services.extract_image import extract_image_text
from services.extract_txt import extract_txt_text
from services.text_cleaner import clean_text
from formatting.formatter import create_docx_from_text

app = Flask(__name__, static_folder="../frontend")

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
    upload_filename = f"{upload_id}.{ext}"
    save_path = UPLOAD_DIR / upload_filename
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

    # Clean text
    cleaned_text = clean_text(raw_text)

    # Title page data from form
    title_data = {
        "Department": request.form.get("department"),
        "Semester": request.form.get("semester"),
        "Subject": request.form.get("subject"),
        "Student Name": request.form.get("student_name"),
        "Roll Number": request.form.get("roll_number"),
        "Experiment Title": request.form.get("experiment_title"),
    }

    # Create DOCX
    output_file = OUTPUT_DIR / f"{upload_id}.docx"
    create_docx_from_text(cleaned_text, output_file, title_data)

    # return send_file(
    #     output_file,
    #     as_attachment=True,
    #     download_name="formatted_document.docx"
    # )
    return jsonify({
    "text": cleaned_text,
    "title_data": title_data
    })

@app.route("/download", methods=["POST"])
def download():
    data = request.json

    cleaned_text = data.get("text")
    title_data = data.get("title_data")

    file_id = str(uuid.uuid4())
    output_file = OUTPUT_DIR / f"{file_id}.docx"

    create_docx_from_text(cleaned_text, output_file, title_data)

    return send_file(
        output_file,
        as_attachment=True,
        download_name="formatted_document.docx"
    )




if __name__ == "__main__":
    app.run(debug=True, port=5000)
