# Image Processing Web App

A simple web-based image processing application built with Flask and Pillow.  
Users can upload an image, choose an operation, and view/download the processed result in the browser.

## Features

- Image upload via web interface
- Supported formats: `PNG`, `JPG`, `JPEG`, `WEBP`, `BMP`, `GIF`
- Available operations:
  - Grayscale
  - Blur (Gaussian blur)
  - Sharpen
  - Edge detection
  - Increase brightness
  - Increase contrast
  - Rotate (90°)
  - Flip horizontally
  - Sepia
  - Black & white (threshold)
  - Resize (50%)
- Side-by-side display of original and processed images
- Download processed image

## Requirements

- Python 3.9+ (recommended)
- `pip`

Python dependencies:

- Flask
- Pillow

## Installation

1. Navigate to the project folder:

```bash
cd odev
```

2. (Recommended) Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

Start the application with:

```bash
python3 app.py
```

By default, the server runs at:

```text
http://127.0.0.1:5000
```

Open this address in your browser.

## Usage

1. On the home page, select an image file.
2. Choose an operation from the dropdown menu.
3. Click **Apply Operation**.
4. The page will display:
   - The original image (left)
   - The processed image (right)
5. Click **Download result** to save the processed image.

## Output Folders

- `uploads/`: Stores uploaded original images.
- `outputs/`: Stores processed images (saved as PNG).

These folders are created automatically when the app runs.

## Project Structure

```text
.
├── app.py              # Flask app and image processing functions
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
├── templates/
│   └── index.html      # Web interface
├── static/
│   └── style.css       # Stylesheet
├── uploads/            # Uploaded images (runtime)
└── outputs/            # Processed images (runtime)
```

## Notes

- Maximum upload size: **10 MB**
- Processed images are saved as `.png` files.
- This project is intended as a simple educational/course project.

## Troubleshooting

- **`ModuleNotFoundError: No module named 'flask'` / `PIL`**
  - Make sure dependencies are installed:
    ```bash
    pip install -r requirements.txt
    ```
- **Port `5000` is already in use**
  - Change the port in `app.py`:
    ```python
    app.run(host="0.0.0.0", port=5001, debug=True)
    ```
  - Then open `http://127.0.0.1:5001`.

## Possible Improvements

- Add parameter controls (sliders) for blur/brightness/threshold
- Show image histograms
- Add face/object detection with OpenCV
- Support chained filters
- Add webcam input
