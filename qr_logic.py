from pathlib import Path
import qrcode
from qrcode.constants import ERROR_CORRECT_M
from PIL import Image


def create_qr_image(
    data: str,
    fill_color: str = "#38BDF8",
    back_color: str = "#0B192C",
    box_size: int = 10,
    border: int = 3,
) -> Image.Image:
    """Create a PIL Image containing a QR code for the given text or URL."""
    cleaned = data.strip()
    if not cleaned:
        raise ValueError("Empty QR data")

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(cleaned)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    return img.convert("RGB")


def save_qr_image(image: Image.Image, target_path: str | Path) -> Path:
    """Save the generated QR PIL Image as a PNG file."""
    path = Path(target_path)
    if path.suffix.lower() != ".png":
        path = path.with_suffix(".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG")
    return path