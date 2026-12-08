from PIL import Image
from PIL import UnidentifiedImageError


BLUE = "\33[34m"
RED = "\33[31m"
GREEN = "\33[32m"
BLACK = "\33[30m"
END = "\33[0m"


class Shape:
    def __init__(self, width: int, height: int, pixels: list[bytes]) -> None:
        self.w: int = width
        self.h: int = height
        self.pixels: list[bytes] = pixels
        self.frames: int = 0
        self.current_frame: int = 0

    @staticmethod
    def _pixels_scale(
        pixels: bytes,
        width: int,
        height: int,
        scale: int
    ) -> bytes:
        rows: list[bytes] = []
        row_size: int = width * 4

        for y in range(height):
            start = y * row_size
            row = pixels[start:start + row_size]

            scaled_row = b"".join(
                row[idx:idx + 4] * scale for idx in range(0, row_size, 4)
            )
            rows.append(scaled_row * scale)

        return b"".join(rows)

    def scale(self, scale: int) -> None:
        if scale <= 1:
            return

        scaled_pixels: list[bytes] = []
        for frame in self.pixels:
            scaled_frame = self._pixels_scale(frame, self.w, self.h, scale)
            scaled_pixels.append(scaled_frame)

        self.w *= scale
        self.h *= scale
        self.pixels = scaled_pixels


def shapeload(png_path: str, scale: int = 1) -> Shape:
    shape = Shape(0, 0, [])

    try:
        img: Image.Image = Image.open(png_path).convert("RGBA")
    except FileNotFoundError:
        raise ValueError(f"file '{png_path}' not found")
    except UnidentifiedImageError:
        raise ValueError(f"file '{png_path}' cannot be open or identified")
    shape.w = img.width
    shape.h = img.height
    shape.pixels.append(img.tobytes())
    shape.frames = 1

    frame = 1
    if png_path.endswith("1.png"):
        while True:
            frame += 1
            png_path = png_path[:-5] + f"{frame}.png"
            try:
                img: Image.Image = Image.open(png_path).convert("RGBA")
            except FileNotFoundError:
                break
            except UnidentifiedImageError:
                raise ValueError(
                    f"file '{png_path}' cannot be open or identified"
                    )
            shape.w = img.width
            shape.h = img.height
            shape.pixels.append(img.tobytes())
            shape.frames += 1
    if scale > 1:
        shape.scale(scale)
    return shape
