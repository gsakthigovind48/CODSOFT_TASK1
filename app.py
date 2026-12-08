
import os
import uuid
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, send_from_directory
)
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "cloud-storage-project"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "pdf", "png", "jpg", "jpeg", "txt", "docx", "csv"
}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def index():
    files = []

    for filename in os.listdir(UPLOAD_FOLDER):
        path = os.path.join(UPLOAD_FOLDER, filename)

        if os.path.isfile(path):
            original_name = filename.split("__", 1)[-1]
            size = round(os.path.getsize(path) / 1024, 2)

            files.append({
                "name": filename,
                "display_name": original_name,
                "size": size
            })

    return render_template("index.html", files=files)


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file or file.filename == "":
        flash("Please select a file.")
        return redirect(url_for("index"))

    original_name = secure_filename(file.filename)

    if not original_name or not allowed_file(original_name):
        flash("File type not allowed.")
        return redirect(url_for("index"))

    unique_name = f"{uuid.uuid4().hex}__{original_name}"
    file.save(os.path.join(UPLOAD_FOLDER, unique_name))

    flash("File uploaded successfully!")
    return redirect(url_for("index"))


@app.route("/download/<path:key>")
def download(key):
    if secure_filename(key) != key:
        return "Invalid filename", 400

    return send_from_directory(
        UPLOAD_FOLDER, key, as_attachment=True
    )


@app.route("/view/<path:key>")
def view_file(key):
    if secure_filename(key) != key:
        return "Invalid filename", 400

    return send_from_directory(
        UPLOAD_FOLDER, key, as_attachment=False
    )


@app.route("/delete/<path:key>", methods=["POST"])
def delete(key):
    if secure_filename(key) != key:
        return "Invalid filename", 400

    path = os.path.join(UPLOAD_FOLDER, key)

    if os.path.isfile(path):
        os.remove(path)
        flash("File deleted successfully!")
    else:
        flash("File not found.")

    return redirect(url_for("index"))


@app.errorhandler(413)
def file_too_large(error):
    flash("File size must be below 10 MB.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
