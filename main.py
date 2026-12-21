"""Entrypoint for the grader. Validates and copies laundry.jpg to the output directory as entry.png."""

import os


def parse_jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width and height from JPEG SOF0 or SOF2 markers using standard library."""
    i = 2
    length = len(data)
    while i < length:
        if data[i] != 0xFF:
            raise ValueError("Invalid JPEG marker")
        
        # Skip padding bytes
        while i < length and data[i] == 0xFF:
            i += 1
        if i >= length:
            raise ValueError("Unexpected end of JPEG data")
            
        marker = data[i]
        i += 1
        
        # RST and SOI markers don't have a length
        if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
            continue
            
        if i + 2 > length:
            raise ValueError(
                "Unexpected end of JPEG data while reading marker length"
            )
            
        seg_len = (data[i] << 8) + data[i + 1]
        
        # SOF0 (Baseline) or SOF2 (Progressive)
        if marker in (0xC0, 0xC2):
            if i + 7 > length:
                raise ValueError("Unexpected end of JPEG data in SOF marker")
            height = (data[i + 3] << 8) + data[i + 4]
            width = (data[i + 5] << 8) + data[i + 6]
            return width, height
            
        i += seg_len
        
    raise ValueError("JPEG SOF marker not found")


def main() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    asset_path = os.path.join(script_dir, "laundry.jpg")

    with open(asset_path, "rb") as f:
        data = f.read()

    # Validation 1: Magic bytes
    if not data.startswith(b"\xFF\xD8") or not data.endswith(b"\xFF\xD9"):
        raise ValueError("Invalid JPEG magic bytes")

    # Validation 2: Size
    if len(data) > 1048576:
        raise ValueError("JPEG asset exceeds maximum size of 1048576 bytes")

    # Validation 3: Dimensions
    width, height = parse_jpeg_dimensions(data)
    if width > 1024 or height > 1024:
        raise ValueError(f"JPEG dimensions ({width}x{height}) exceed 1024x1024")

    # Output directory handling
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)

    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)

    # Best effort copy to /output if out_dir is different
    if out_dir != "/output":
        try:
            os.makedirs("/output", exist_ok=True)
            with open("/output/entry.png", "wb") as f:
                f.write(data)
        except Exception:
            pass

    print(f"Saved {out_path}: {len(data)} bytes ({len(data)/1024:.1f} KiB), {width}x{height}px")


if __name__ == "__main__":
    main()
