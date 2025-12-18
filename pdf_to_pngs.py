"""
PDF to PNG Converter
Extracts and crops card images from a PDF into individual PNG files.
"""

import os
from pathlib import Path
from typing import List
from PIL import Image
from pdf2image import convert_from_path


# ===== CONFIGURATION =====
FRONTS_PDF = "input/fronts.pdf"
FRONTS_OUTPUT_DIR = "input/fronts"
DPI = 300

CROP_X = 1838
CROP_Y = 1450
CROP_WIDTH = 4633
CROP_HEIGHT = 6858
# ========================


def load_image(filepath: str) -> Image.Image:
    return Image.open(filepath)


def save_image(image: Image.Image, filepath: str) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    image.save(filepath, quality=95)


def load_pdf_pages(pdf_path: str) -> List[Image.Image]:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    print(f"Loading pages from {pdf_path}...")
    images = convert_from_path(pdf_path, dpi=DPI)
    print(f"Loaded {len(images)} pages")
    return images


def crop_image(image: Image.Image) -> Image.Image:
    box = (CROP_X, CROP_Y, CROP_X + CROP_WIDTH, CROP_Y + CROP_HEIGHT)
    return image.crop(box)


def extract_and_crop_cards(pdf_path: str) -> List[str]:
    os.makedirs(FRONTS_OUTPUT_DIR, exist_ok=True)

    pages = load_pdf_pages(pdf_path)
    output_files = []

    for idx, page in enumerate(pages, 1):
        print(f"Processing page {idx}/{len(pages)}")
        cropped = crop_image(page)

        output_path = Path(FRONTS_OUTPUT_DIR) / f"card_{idx:03d}.png"
        save_image(cropped, str(output_path))
        output_files.append(str(output_path))

    print(f"\nExtracted {len(output_files)} cards")
    return output_files


def process_back_card(back_image_path: str, output_path: str) -> None:
    if not os.path.exists(back_image_path):
        print(f"Warning: {back_image_path} not found, skipping back card processing")
        return

    print(f"Processing back card from {back_image_path}...")
    back = load_image(back_image_path)
    print(f"  Original size: {back.width}x{back.height} px")

    scale_x = back.width / (CROP_X + CROP_WIDTH)
    scale_y = back.height / (CROP_Y + CROP_HEIGHT)
    scale = (scale_x + scale_y) / 2

    print(f"  Detected scale: {scale:.1f}x")

    if scale > 1.5:
        crop_x = int(CROP_X * scale)
        crop_y = int(CROP_Y * scale)
        crop_width = int(CROP_WIDTH * scale)
        crop_height = int(CROP_HEIGHT * scale)
        print(
            f"  Using scaled coordinates: ({crop_x}, {crop_y}, {crop_width}, {crop_height})"
        )
    else:
        crop_x = CROP_X
        crop_y = CROP_Y
        crop_width = CROP_WIDTH
        crop_height = CROP_HEIGHT

    if back.width < crop_x + crop_width or back.height < crop_y + crop_height:
        print(f"  Warning: Image too small for crop region!")
        print(
            f"  Need at least {crop_x + crop_width}x{crop_y + crop_height}, got {back.width}x{back.height}"
        )
        return

    box = (crop_x, crop_y, crop_x + crop_width, crop_y + crop_height)
    cropped = back.crop(box)
    print(f"  Cropped size: {cropped.width}x{cropped.height} px")
    save_image(cropped, output_path)
    print(f"  Saved to {output_path}")


def main():
    print("=== PDF to PNG Converter ===\n")

    extract_and_crop_cards(FRONTS_PDF)

    os.makedirs(FRONTS_OUTPUT_DIR, exist_ok=True)
    back_output = Path(FRONTS_OUTPUT_DIR) / "back.png"
    process_back_card("input/back.png", str(back_output))

    print(f"\n=== Complete! ===")
    print(f"Output: {FRONTS_OUTPUT_DIR}/")
    print(f"Ready for card arrangement")


if __name__ == "__main__":
    main()
