# Installing Tesseract OCR on Windows

## Prerequisites

- Windows 10 or later
- Administrator privileges

## Installation Steps

### 1. Download Tesseract

1. Go to: https://github.com/UB-Mannheim/tesseract/wiki
2. Download the latest installer for Windows (e.g., `tesseract-ocr-w64-setup-5.3.x.exe`)

### 2. Install Tesseract

1. Run the installer
2. Choose installation directory (default: `C:\Program Files\Tesseract-OCR`)
3. **Important**: During installation, make sure to select "Additional language data (download)" if you need non-English languages

### 3. Add to PATH (Optional but Recommended)

1. Open System Properties → Advanced → Environment Variables
2. Under "System variables", find "Path" and click "Edit"
3. Click "New" and add: `C:\Program Files\Tesseract-OCR`
4. Click "OK" to save

### 4. Verify Installation

Open PowerShell and run:

```powershell
tesseract --version
```

You should see version information.

### 5. Configure .env

Update your `.env` file:

```
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
TESSDATA_PREFIX=C:\Program Files\Tesseract-OCR\tessdata
OCR_LANGUAGES=eng
OCR_ENABLED=true
```

### 6. Test OCR

Create a test script:

```python
from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Test with an image
text = pytesseract.image_to_string(Image.open('test.png'))
print(text)
```

## Additional Language Packs

If you need additional languages:

1. Download language data from: https://github.com/tesseract-ocr/tessdata
2. Copy `.traineddata` files to: `C:\Program Files\Tesseract-OCR\tessdata`
3. Update `.env`: `OCR_LANGUAGES=eng+fra+deu` (for English, French, German)

## Troubleshooting

### "tesseract is not recognized"

- Verify installation path
- Check PATH environment variable
- Restart PowerShell/terminal

### "Failed to load language 'eng'"

- Ensure `tessdata` directory exists
- Check that `eng.traineddata` file is present
- Verify TESSDATA_PREFIX environment variable

### Poor OCR quality

- Increase DPI: `OCR_DPI=300` or higher
- Ensure image has good contrast
- Pre-process image (grayscale, threshold, denoise)

## References

- Tesseract Documentation: https://tesseract-ocr.github.io/
- pytesseract: https://pypi.org/project/pytesseract/
