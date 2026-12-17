import os
import uuid
from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp", "gif"}

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = "image-processing-demo"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


OPERATIONS = [
    ("grayscale", "Grayscale"),
    ("blur", "Blur"),
    ("sharpen", "Sharpen"),
    ("edge", "Edge detection"),
    ("brightness", "Increase brightness"),
    ("contrast", "Increase contrast"),
    ("rotate", "Rotate (90°)"),
    ("flip", "Flip horizontally"),
    ("sepia", "Sepia"),
    ("threshold", "Black & white (threshold)"),
    ("resize", "Resize (50%)"),
]


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def unique_name(filename: str) -> str:
    ext = filename.rsplit(".", 1)[1].lower()
    return f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.{ext}"


def apply_sepia(image: Image.Image) -> Image.Image:
    img = image.convert("RGB")
    pixels = img.load()
    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            tr = int(0.393 * r + 0.769 * g + 0.189 * b)
            tg = int(0.349 * r + 0.686 * g + 0.168 * b)
            tb = int(0.272 * r + 0.534 * g + 0.131 * b)
            pixels[x, y] = (min(255, tr), min(255, tg), min(255, tb))
    return img


def apply_threshold(image: Image.Image, threshold: int = 128) -> Image.Image:
    gray = image.convert("L")
    return gray.point(lambda p: 255 if p > threshold else 0, mode="1").convert("RGB")


def process_image(image: Image.Image, operation: str) -> Image.Image:
    # Work on a copy; keep conversions consistent for processing/output.
    img = image.copy()

    if operation == "grayscale":
        return ImageOps.grayscale(img).convert("RGB")
    if operation == "blur":
        return img.filter(ImageFilter.GaussianBlur(radius=2))
    if operation == "sharpen":
        return img.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
    if operation == "edge":
        edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
        return ImageOps.autocontrast(edges).convert("RGB")
    if operation == "brightness":
        return ImageEnhance.Brightness(img).enhance(1.35)
    if operation == "contrast":
        return ImageEnhance.Contrast(img).enhance(1.5)
    if operation == "rotate":
        return img.rotate(-90, expand=True)
    if operation == "flip":
        return ImageOps.mirror(img)
    if operation == "sepia":
        return apply_sepia(img)
    if operation == "threshold":
        return apply_threshold(img, threshold=128)
    if operation == "resize":
        w, h = img.size
        return img.resize((max(1, w // 2), max(1, h // 2)), Image.LANCZOS)

    raise ValueError("Unknown operation")


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        operations=OPERATIONS,
        original=None,
        result=None,
        selected_op=OPERATIONS[0][0],
    )


@app.route("/process", methods=["POST"])
def process():
    operation = request.form.get("operation", "")
    valid_ops = {key for key, _ in OPERATIONS}
    if operation not in valid_ops:
        flash("Invalid operation selection.")
        return redirect(url_for("index"))

    file = request.files.get("image")
    if not file or not file.filename:
        flash("Please select an image file.")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Unsupported file type. Allowed formats: png, jpg, jpeg, webp, bmp, gif.")
        return redirect(url_for("index"))

    original_name = unique_name(file.filename)
    original_path = os.path.join(UPLOAD_DIR, original_name)
    file.save(original_path)

    try:
        with Image.open(original_path) as img:
            # Normalize mode for consistent processing/output.
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA") if "A" in img.getbands() else img.convert("RGB")
            else:
                img = img.copy()

            processed = process_image(img, operation)

            result_name = f"result_{operation}_{original_name.rsplit('.', 1)[0]}.png"
            result_path = os.path.join(OUTPUT_DIR, result_name)
            processed.save(result_path, format="PNG")
    except Exception as exc:
        flash(f"An error occurred while processing the image: {exc}")
        return redirect(url_for("index"))

    return render_template(
        "index.html",
        operations=OPERATIONS,
        original=original_name,
        result=result_name,
        selected_op=operation,
    )


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/outputs/<path:filename>")
def output_file(filename):
    return send_from_directory(OUTPUT_DIR, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
