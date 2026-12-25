from PIL import Image
from PIL import UnidentifiedImageError
import os

BLUE = "\33[34m"
RED = "\33[31m"
GREEN = "\33[32m"
BLACK = "\33[30m"
END = "\33[0m"


class Sprite:
    def __init__(self, width: int, height: int, pixels: list[bytes]) -> None:
        self.w: int = width
        self.h: int = height
        self.sprites: dict[list[bytes]] = pixels
        self.sprite_count: int = 0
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

    def _scale_sprites(self, scale: int, sprites: list[bytes]) -> list[bytes]:

        scaled_pixels: list[bytes] = []
        for sprite in sprites:
            scaled_frame = self._pixels_scale(sprite, self.w, self.h, scale)
            scaled_pixels.append(scaled_frame)

        return scaled_pixels


    def scale(self, scale: int) -> None:
        if scale <= 1:
            return
        for k, v in self.sprites.items():
            self.sprites[k] = self._scale_sprites(scale, v)
        self.w *= scale
        self.h *= scale

def _load_a_direction(dir_path: str) -> list[bytes]:
    list_of_frames = []
    try:
        frame_files = os.listdir(dir_path)
    except FileExistsError:
        raise ValueError(f"cant find dir '{dir_path}'")

    for file in sorted(frame_files):
        img: Image.Image = Image.open(f"{dir_path}/{file}").convert("RGBA")
        list_of_frames.append(img.tobytes())

    return list_of_frames

def sprite_load(dir_path: str, scale: int = 1, static_direction = False) -> Sprite:
    sprite = Sprite(0, 0, {})

    sprite.sprites["default"] = _load_a_direction(f"{dir_path}/default")

    sprite.w = 24
    sprite.h = 24
    if scale > 1:
        sprite.scale(scale)
    return sprite
