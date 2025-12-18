"""
Card Sheet Compiler
Arranges card images into printable A4 sheets with front/back layout.
"""

import os
from pathlib import Path
from typing import List, Tuple
from PIL import Image


# ===== CONFIGURATION =====
FRONTS_DIR = "input/fronts"
BACK_IMAGE = "input/fronts/back.png"
OUTPUT_DIR = "output"

A4_WIDTH_MM = 297
A4_HEIGHT_MM = 210
DPI = 300

A4_WIDTH_PX = int(A4_WIDTH_MM / 25.4 * DPI)
A4_HEIGHT_PX = int(A4_HEIGHT_MM / 25.4 * DPI)

MARGIN_PX = 30
CARDS_PER_ROW = 4
CARDS_PER_COL = 2
# ========================


def load_image(filepath: str) -> Image.Image:
    img = Image.open(filepath)
    if img.mode == "RGBA":
        rgb_img = Image.new("RGB", img.size, (255, 255, 255))
        rgb_img.paste(img, mask=img.split()[3])
        return rgb_img
    elif img.mode != "RGB":
        return img.convert("RGB")
    return img


def save_image(image: Image.Image, filepath: str) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    image.save(filepath, quality=95)


def load_card_images(directory: str) -> List[Image.Image]:
    if not os.path.exists(directory):
        raise FileNotFoundError(f"Directory not found: {directory}")

    print(f"Loading cards from {directory}...")
    images = []

    for filepath in sorted(Path(directory).glob("card_*.png")):
        img = load_image(str(filepath))
        images.append(img)

    print(f"Loaded {len(images)} card images")
    return images


def scale_card_to_fit(
    card: Image.Image, target_width: int, target_height: int
) -> Image.Image:
    card_aspect = card.width / card.height
    target_aspect = target_width / target_height

    if card_aspect > target_aspect:
        new_width = target_width
        new_height = int(target_width / card_aspect)
    else:
        new_height = target_height
        new_width = int(target_height * card_aspect)

    return card.resize((new_width, new_height), Image.LANCZOS)


def calculate_card_layout() -> Tuple[int, int, int, int]:
    available_width = A4_WIDTH_PX - (2 * MARGIN_PX)
    available_height = A4_HEIGHT_PX - (2 * MARGIN_PX)

    target_card_width = available_width // CARDS_PER_ROW
    target_card_height = available_height // CARDS_PER_COL

    total_cards_width = CARDS_PER_ROW * target_card_width
    total_cards_height = CARDS_PER_COL * target_card_height
    spacing_x = max(0, (available_width - total_cards_width) // (CARDS_PER_ROW + 1))
    spacing_y = max(0, (available_height - total_cards_height) // (CARDS_PER_COL + 1))

    return spacing_x, spacing_y, target_card_width, target_card_height


def create_card_sheet(
    cards: List[Image.Image],
    spacing_x: int,
    spacing_y: int,
    target_card_width: int,
    target_card_height: int,
) -> Image.Image:
    sheet = Image.new("RGB", (A4_WIDTH_PX, A4_HEIGHT_PX), "white")
    cards_to_place = min(len(cards), CARDS_PER_ROW * CARDS_PER_COL)

    for idx in range(cards_to_place):
        row = idx // CARDS_PER_ROW
        col = idx % CARDS_PER_ROW

        card = scale_card_to_fit(cards[idx], target_card_width, target_card_height)

        x = MARGIN_PX + spacing_x + col * (target_card_width + spacing_x)
        y = MARGIN_PX + spacing_y + row * (target_card_height + spacing_y)

        sheet.paste(card, (x, y))

    return sheet


def create_back_sheet(
    back: Image.Image,
    spacing_x: int,
    spacing_y: int,
    target_card_width: int,
    target_card_height: int,
    num_cards: int,
) -> Image.Image:
    sheet = Image.new("RGB", (A4_WIDTH_PX, A4_HEIGHT_PX), "white")

    scaled_back = scale_card_to_fit(back, target_card_width, target_card_height)
    scaled_back = scaled_back.transpose(Image.FLIP_TOP_BOTTOM)

    for idx in range(min(num_cards, CARDS_PER_ROW * CARDS_PER_COL)):
        row = idx // CARDS_PER_ROW
        col = idx % CARDS_PER_ROW
        mirrored_row = CARDS_PER_COL - 1 - row

        x = MARGIN_PX + spacing_x + col * (target_card_width + spacing_x)
        y = MARGIN_PX + spacing_y + mirrored_row * (target_card_height + spacing_y)

        sheet.paste(scaled_back, (x, y))

    return sheet


def arrange_cards(
    back: Image.Image, fronts: List[Image.Image]
) -> List[Tuple[Image.Image, Image.Image]]:
    if not fronts:
        print("No front cards to arrange")
        return []

    sample_card = fronts[0]
    card_width = sample_card.width
    card_height = sample_card.height

    print(f"Card dimensions: {card_width}x{card_height} px")
    print(f"A4 landscape: {A4_WIDTH_PX}x{A4_HEIGHT_PX} px")
    print(
        f"Available area: {A4_WIDTH_PX - 2*MARGIN_PX}x{A4_HEIGHT_PX - 2*MARGIN_PX} px"
    )

    spacing_x, spacing_y, target_width, target_height = calculate_card_layout()

    cards_per_sheet = CARDS_PER_ROW * CARDS_PER_COL

    print(f"Layout: {CARDS_PER_ROW}x{CARDS_PER_COL} cards per sheet (landscape)")
    print(f"Cards per sheet: {cards_per_sheet}")
    print(f"Scaled card size: {target_width}x{target_height} px")
    print(
        f"Total sheets needed: {(len(fronts) + cards_per_sheet - 1) // cards_per_sheet}"
    )

    sheets = []

    for i in range(0, len(fronts), cards_per_sheet):
        batch = fronts[i : i + cards_per_sheet]
        num_cards_in_batch = len(batch)

        front_sheet = create_card_sheet(
            batch, spacing_x, spacing_y, target_width, target_height
        )

        back_sheet = create_back_sheet(
            back, spacing_x, spacing_y, target_width, target_height, num_cards_in_batch
        )

        sheets.append((front_sheet, back_sheet))

    return sheets


def main():
    print("=== Card Sheet Compiler ===\n")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Step 1: Loading card images...")
    front_images = load_card_images(FRONTS_DIR)

    if not front_images:
        print("No card images found!")
        return

    print(f"Actual front cards loaded: {len(front_images)}")

    print("Step 2: Loading back card...")
    if not os.path.exists(BACK_IMAGE):
        raise FileNotFoundError(
            f"Back card not found: {BACK_IMAGE}\nRun pdf_to_pngs.py first to process the back image"
        )
    back_image = load_image(BACK_IMAGE)

    print("\nStep 3: Arranging cards on A4 sheets...")
    sheets = arrange_cards(back_image, front_images)

    print("\nStep 4: Saving printable PDF...")
    pdf_path = Path(OUTPUT_DIR) / "printable_cards.pdf"

    all_pages = []
    for idx, (front_sheet, back_sheet) in enumerate(sheets, 1):
        all_pages.append(front_sheet.convert("RGB"))
        all_pages.append(back_sheet.convert("RGB"))

    if all_pages:
        all_pages[0].save(
            str(pdf_path), save_all=True, append_images=all_pages[1:], resolution=DPI
        )
        print(f"Saved PDF: {pdf_path}")

    print(f"\n=== Complete! ===")
    print(f"Output: {pdf_path}")
    print(f"\nPrint instructions:")
    print(f"1. Print odd pages (1, 3, 5...) - these are the fronts")
    print(f"2. Flip stack on long edge")
    print(f"3. Print even pages (2, 4, 6...) - these are the backs")
    print(f"4. Cut cards apart in {CARDS_PER_ROW}x{CARDS_PER_COL} grid")


if __name__ == "__main__":
    main()
