from PIL import Image
from PIL import UnidentifiedImageError
import os

BLUE = "\33[34m"
RED = "\33[31m"
GREEN = "\33[32m"
BLACK = "\33[30m"
END = "\33[0m"


class Character:
    def __init__(self) -> None:
        self.w: int | None = None
        self.h: int | None = None
        self.animations: dict[str, list[bytes]] = {}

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
            start: int = y * row_size
            row: bytes = pixels[start:start + row_size]

            scaled_row: bytes = b"".join(
                row[idx:idx + 4] * scale for idx in range(0, row_size, 4)
            )
            rows.append(scaled_row * scale)

        return b"".join(rows)

    def _scale_direction(self, scale: int, frames: list[bytes]) -> list[bytes]:

        scaled_frames: list[bytes] = []
        for frame in frames:
            scaled_frame: bytes = self._pixels_scale(
                frame, self.w, self.h, scale
            )
            scaled_frames.append(scaled_frame)

        return scaled_frames

    def scale(self, scale: int) -> None:
        if scale <= 1:
            return
        for animation, frames in self.animations.items():
            self.animations[animation] = self._scale_direction(scale, frames)
        self.w *= scale
        self.h *= scale


def _load_frame(frame_path: str) -> tuple[int, int, bytes]:
    try:
        frame: Image.Image = Image.open(frame_path).convert("RGBA")
    except UnidentifiedImageError:
        raise ValueError(f"cant load image '{frame_path}'")

    return frame.width, frame.height, frame.tobytes()


def _load_animation(animation_path: str) -> tuple[int, int, list[bytes]]:
    frames: list[bytes] = []
    try:
        frame_files: list[str] = os.listdir(animation_path)
    except FileExistsError:
        raise ValueError(f"cant find dir '{animation_path}'")

    for frame_file in sorted(frame_files):
        if frame_file.startswith("."):
            continue
        w, h, pixels = _load_frame(f"{animation_path}/{frame_file}")
        frames.append(pixels)

    return w, h, frames


def load_character(
        character_path: str,
        scale: int = 1,
        ) -> Character:
    character: Character = Character()

    for animation in os.listdir(character_path):

        # if dir is empty, skip it
        if not os.listdir(f"{character_path}/{animation}"):
            continue

        animation_path = f"{character_path}/{animation}"
        w, h, frames = _load_animation(animation_path)

        if character.w is None or character.h is None:
            character.w, character.h = w, h
        elif character.w != w or character.h != h:
            raise ValueError(
                f"animation '{animation}' has different size than previous animations"
            )
        character.animations[animation] = frames

    if scale > 1:
        character.scale(scale)
    return character
