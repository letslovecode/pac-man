import sys
import time
import ctypes
from .libmlx import (
    mlx,
    mlx_image_t,
    mlx_keyfunc,
)
from .ShapeMod import load_character, Character
from typing import Any
from collections import deque
from dataclasses import dataclass

X = 0
Y = 1
W = 0
H = 1

UP = "up"
DOWN = "down"
LEFT = "left"
RIGHT = "right"
STILL = "still"

GHOST_SPEED = 60.0
PACMAN_SPEED = 80.0

# constants
PACMAN_ID = 0
GHOST_ID = 1
DOT_ID = 2
BIG_POING_ID = 3

# types
t_point = tuple[int, int]
t_size = tuple[int, int]


@dataclass
class Animation:
    frames: list[bytes]
    count: int


class MlxCharacter:
    def __init__(
        self,
        shape: Character,
        pos: t_point,
        img: 'ctypes._Pointer[mlx_image_t]',
        animations: dict[str, Animation] = {}
    ) -> None:
        self.shape: Character = shape
        self.animations: dict[str, Animation] = animations
        self.animation: Animation = animations["default"]
        self.animation_elapsed = 0.0
        self.animation_duration = 1.0 / 16.0
        self.animation_count = len(self.animation.frames)
        self.animation_index = 0
        self.img: 'ctypes._Pointer[mlx_image_t]' | None = img
        self.pos: t_point = pos

    def set_animation(self, name: str) -> None:
        if self.animation == self.animations[name]:
            return
        self.animation = self.animations[name]

    def update(self, dt: float) -> None:
        self.animation_elapsed += dt
        if self.animation_elapsed >= self.animation_duration:
            self.next_frame()
            self.animation_elapsed -= self.animation_duration

    def set_frame(self, index: int) -> None:
        self.animation_index = index
        self.animation_elapsed = 0.0
        pixels = self.animation.frames[self.animation_index]
        ctypes.memmove(self.img.contents.pixels, pixels, len(pixels))

    def next_frame(self) -> None:
        self.animation_index = (
            (self.animation_index + 1) % self.animation_count
        )
        pixels = self.animation.frames[self.animation_index]
        ctypes.memmove(self.img.contents.pixels, pixels, len(pixels))


class Ghost(MlxCharacter):
    def __init__(
        self,
        shape: Character,
        pos: t_point,
        img: 'ctypes._Pointer[mlx_image_t]',
        speed: float,
        animations: dict[str, Animation]
    ) -> None:
        super().__init__(shape, pos, img, animations=animations)
        self.speed: float = speed
        self.animation_queue: deque[dict[str, Any]] = deque()

    @property
    def move_state(self) -> str:
        if self.animation_queue:
            return self.animation_queue[0]["direction"]
        return STILL


class Pacman(MlxCharacter):
    def __init__(
        self,
        shape: Character,
        pos: t_point,
        img: 'ctypes._Pointer[mlx_image_t]',
        speed: float,
        animations: dict[str, Animation]
    ) -> None:
        super().__init__(shape, pos, img, animations=animations)
        self.move_state = STILL
        self.speed: float = speed
        self.pixel_dept: int = 0
        self.pixel_fraction = 0.0
        self.direction_queue: int | None = None
        self.target_cell: t_point | None = pos


class Dot(MlxCharacter):
    def __init__(
        self,
        shape: Character,
        pos: t_point,
        img: 'ctypes._Pointer[mlx_image_t]',
        animations: dict[str, Animation]
    ) -> None:
        super().__init__(shape, pos, img, animations)
        self.enabled: bool = True


class Window:
    def __init__(
        self,
        map_w: int = 16,
        map_h: int = 8,
        cell_size: int = 48,
        wall_size: int = 20,
        scale: int = 3,
        margin: t_size = (64, 64),
        title: bytes = b"package manager",
        resize: bool = False,
        with_menu: bool = True,
    ) -> None:

        self.game_stopped = False

        # debugging
        self.enable_logging = True
        self.logger = sys.stderr.write

        self._map: list[list[int]] = []

        self.w: int = map_w
        self.h: int = map_h
        self.scale: int = scale
        self.margin: t_size = margin
        self.space: int = margin[W] // 2 if with_menu else 0

        self.menu_size: t_size = (200, 200)
        if not with_menu:
            self.menu_size = (0, 0)
        self.abs_cell_size: int = cell_size
        self.abs_wall_size: int = wall_size

        # scaling
        self.menu_size = (
            self.menu_size[W] * self.scale,
            self.menu_size[H] * self.scale,
        )
        self.space *= self.scale
        self.abs_cell_size *= self.scale
        self.abs_wall_size *= self.scale

        # frame sizing
        self.abs_frame_w: int = (
            self.abs_wall_size + self.abs_cell_size
        ) * self.w + self.abs_wall_size
        self.abs_frame_h: int = (
            self.abs_wall_size + self.abs_cell_size
        ) * self.h + self.abs_wall_size
        # abs pos
        abs_w = (
            (
                (
                    self.abs_wall_size +
                    self.abs_cell_size
                    ) *
                self.w +
                self.abs_wall_size
                    )
            + margin[W] * 2
            + self.space
            + self.menu_size[W]
        )
        abs_h = max(
            (
                (
                    self.abs_wall_size +
                    self.abs_cell_size
                    ) *
                self.h +
                self.abs_wall_size
                    )
            + margin[H] * 2,
            self.menu_size[H] + margin[H] * 2,
        )
        self.abs_w: int = abs_w
        self.abs_h: int = abs_h
        self.dont_free: list[Any] = []

        # menu pos
        self.menu_pos = (
            self.margin[W] + self.abs_frame_w + self.space,
            self.margin[H])

        self.ptr = mlx.mlx_init(self.abs_w, self.abs_h, title, resize)

        # backgound image
        self.img_bg = mlx.mlx_new_image(self.ptr, self.abs_w, self.abs_h)
        if not self.img_bg:
            raise RuntimeError("Image allocation failed")
        self._fill_image(self.img_bg, 0x0A0A0AFF)
        mlx.mlx_image_to_window(self.ptr, self.img_bg, 0, 0)

        # frame image
        self.img_frame = mlx.mlx_new_image(
            self.ptr, self.abs_frame_w, self.abs_frame_h
            )
        if not self.img_frame:
            raise RuntimeError("Image allocation failed")
        mlx.mlx_image_to_window(self.ptr, self.img_frame, margin[W], margin[H])

        self.img_frame_debug = mlx.mlx_new_image(
            self.ptr, self.abs_frame_w, self.abs_frame_h
        )
        if not self.img_frame_debug:
            raise RuntimeError("Image allocation failed")
        mlx.mlx_image_to_window(
            self.ptr,
            self.img_frame_debug,
            margin[W],
            margin[H]
            )

        # menu image
        if with_menu:
            self.img_menu = mlx.mlx_new_image(
                self.ptr, self.menu_size[W], self.menu_size[H]
            )
            if not self.img_menu:
                raise RuntimeError("Image allocation failed")
            self._fill_image(self.img_menu, 0x3939A9FF)
            mlx.mlx_image_to_window(
                self.ptr, self.img_menu, self.menu_pos[X], self.menu_pos[Y]
            )

        self._ghosts: dict[int, Ghost] = {}
        self._ghosts_len: int = 0

        self._dots: dict[int, Dot] = {}
        self._dots_len: int = 0

        self._pacman: Pacman | None = None

    def log_mssg(self, message: str, title: str) -> None:
        if self.enable_logging:
            self.logger(f"[{title}] {message}\n")

    def _check_grid_bounds(self, p: t_point) -> bool:
        if p[X] < 0 or p[X] >= self.w:
            return False
        if p[Y] < 0 or p[Y] >= self.h:
            return False
        return True

    def _frame_abs_pos(
            self,
            pos: t_point,
            with_margin: bool = False
            ) -> t_point:
        abs_pos = (
            pos[X] * (
                self.abs_wall_size + self.abs_cell_size) + self.abs_wall_size,
            pos[Y] * (
                self.abs_wall_size + self.abs_cell_size) + self.abs_wall_size,
        )
        if with_margin:
            abs_pos = (
                abs_pos[X] + self.margin[X], abs_pos[Y] + self.margin[Y])
        return abs_pos

    def _align_to_grid(
        self,
        pos: t_point,
        size: t_size,
        abs_pos: bool = False,
        with_margin: bool = False,
    ) -> t_point:
        if not abs_pos:
            pos = self._frame_abs_pos(pos, with_margin)
        offsetx = (self.abs_cell_size) - size[W]
        offsety = (self.abs_cell_size) - size[H]
        return (pos[X] + offsetx // 2, pos[Y] + offsety // 2)

    def _cell_center_abs_pos(self, cell: t_point) -> t_point:
        x = self.margin[X] + self.abs_wall_size + (
            self.abs_cell_size + self.abs_wall_size
            ) * cell[X] + self.abs_cell_size // 2
        y = self.margin[Y] + self.abs_wall_size + (
            self.abs_cell_size + self.abs_wall_size
            ) * cell[Y] + self.abs_cell_size // 2
        return (x, y)

    def _center_of_cell_abs_pos(self, cell: t_point) -> t_point:
        x = self.margin[X] + self.abs_wall_size + (
            self.abs_cell_size + self.abs_wall_size
            ) * cell[X] + self.abs_cell_size // 2
        y = self.margin[Y] + self.abs_wall_size + (
            self.abs_cell_size + self.abs_wall_size
            ) * cell[Y] + self.abs_cell_size // 2
        return (x, y)

    def _center_of_img_abs_pos(
            self, img: 'ctypes._Pointer[mlx_image_t]'
    ) -> t_point:
        instance = img.contents.instances[0]
        x = instance.x + img.contents.width // 2
        y = instance.y + img.contents.height // 2
        return (x, y)

    def _get_ghost_cell(self, ghost: Ghost) -> t_point:
        ghost_abs_pos = self._center_of_img_abs_pos(ghost.img)
        x = (
            ghost_abs_pos[X] - self.margin[X] - self.abs_wall_size
            ) // (self.abs_cell_size + self.abs_wall_size)
        y = (
            ghost_abs_pos[Y] - self.margin[Y] - self.abs_wall_size
            ) // (self.abs_cell_size + self.abs_wall_size)
        return (x, y)

    @staticmethod
    def _fill_image(img: 'ctypes._Pointer[mlx_image_t]', color: int):
        size = img.contents.width * img.contents.height
        buffer = color.to_bytes(4, "big") * size
        ctypes.memmove(img.contents.pixels, buffer, size * 4)

    def _gridify(
        self,
        wall_color: int = 0x444480FF,
        cell_color: int = 0x202020FF
    ) -> None:
        img = self.img_frame
        wall_size = self.abs_wall_size
        cell_size = self.abs_cell_size

        wall_byte = wall_color.to_bytes(4, "big")
        cell_byte = cell_color.to_bytes(4, "big")

        wall_bytes = wall_byte * wall_size
        cell_bytes = cell_byte * cell_size

        row_edge = (
            (wall_bytes + wall_byte * cell_size) * self.w + wall_bytes
        ) * self.abs_wall_size

        row_cell = (
            (wall_bytes + cell_bytes) * self.w + wall_bytes
        ) * self.abs_cell_size

        buffer = (row_edge + row_cell) * self.h + row_edge
        # horizental grid
        ctypes.memmove(img.contents.pixels, buffer, len(buffer))

    def draw_map(
        self,
        map: list[list[int]],
        cell_color=0x000000FF,
        wall_color=0x3939A9FF,
        blocked_cell_color=0x8080FFFF,
    ) -> None:

        map_w = len(map[X])
        map_h = len(map)
        img = self.img_frame

        if map_w != self.w or map_h != self.h:
            raise ValueError(
                f"Map size ({map_w}, {map_h})",
                f" does not match window size ({self.w}, {self.h})"
            )
        closed_cell_color = blocked_cell_color
        empty_area_color = cell_color

        buffer = bytearray()
        wall_size = self.abs_wall_size
        cell_size = self.abs_cell_size

        edge_bytes = wall_color.to_bytes(4, "big") * wall_size
        corner_bytes = wall_color.to_bytes(4, "big") * wall_size
        null_corner_bytes = empty_area_color.to_bytes(4, "big") * wall_size

        wall_bytes = wall_color.to_bytes(4, "big") * cell_size
        cell_bytes = empty_area_color.to_bytes(4, "big") * cell_size
        closed_cell_bytes = closed_cell_color.to_bytes(4, "big") * cell_size

        # upper_wall
        buffer.extend(
            ((corner_bytes + wall_bytes) *
             self.w + corner_bytes) * self.abs_wall_size
        )

        for y, row in enumerate(map):
            center_buff = bytearray()
            lower_buff = bytearray()

            center_buff.extend(edge_bytes)
            lower_buff.extend(corner_bytes)
            for x, cell in enumerate(row):
                right_cell = map[y][x + 1] if x < map_w - 1 else -1
                buttom_cell = map[y + 1][x] if y < map_h - 1 else -1
                if cell == 0b1111:
                    center_buff.extend(closed_cell_bytes)
                else:
                    center_buff.extend(cell_bytes)

                # east wall
                if cell & 0b0010:
                    center_buff.extend(edge_bytes)
                else:
                    center_buff.extend(null_corner_bytes)

                # south wall
                if cell & 0b0100:
                    lower_buff.extend(wall_bytes)
                else:
                    lower_buff.extend(cell_bytes)
                if (
                    cell & 0b0110
                    or (right_cell != -1 and right_cell & 0b0100)
                    or (buttom_cell != -1 and buttom_cell & 0b0010)
                ):
                    lower_buff.extend(corner_bytes)
                else:
                    lower_buff.extend(null_corner_bytes)

            buffer.extend(center_buff * cell_size)
            buffer.extend(lower_buff * wall_size)

        ctypes.memmove(img.contents.pixels, bytes(buffer), len(buffer))
        self._map = map

    @staticmethod
    def _draw_line(
        img: 'ctypes._Pointer[mlx_image_t]', a: t_point, b: t_point, color: int
    ) -> None:

        pixel_bytes = color.to_bytes(4, "big")
        img_ptr = ctypes.addressof(img.contents.pixels.contents)

        start = a
        end = b

        size = max(abs(end[X] - start[X]), abs(end[Y] - start[Y]))
        dx = (end[X] - start[X]) / size
        dy = (end[Y] - start[Y]) / size

        x = start[X]
        y = start[Y]
        for _ in range(size):
            offset = (img.contents.width * round(y) + round(x)) * 4
            ctypes.memmove(img_ptr + round(offset), pixel_bytes, 4)
            x += dx
            y += dy

    def draw_line(
        self,
        a: t_point,
        b: t_point,
        color: int = 0xFFFFFFFF,
    ) -> None:
        """draws line from point a to b,
        this is a very slow methode and should be used when debugging only

        Args:
            img (ctypes._Pointer[mlx_image_t]): poiter to image to draw into
            a (tuple[int, int]): start point
            b (tuple[int, int]): end point
            color (int): line color
        """

        self.log_mssg(f"Drawing line from {a} to {b}", "debug")
        if a[X] >= self.w or a[X] < 0 or a[Y] >= self.h or a[Y] < 0:
            raise ValueError(f"drawing line error: point {a} out of frame")
        if b[X] >= self.w or b[X] < 0 or b[Y] >= self.h or b[Y] < 0:
            raise ValueError(f"drawing line error: point {b} out of frame")

        a = self._align_to_grid(a, (0, 0))
        b = self._align_to_grid(b, (0, 0))
        img = self.img_frame_debug
        self._draw_line(img, a, b, color)
        self.log_mssg(f"Drew line from {a} to {b}", "debug")

    def _add_pacman(self, png_path: str, pos: t_point = (0, 0)) -> None:
        if self._pacman is not None:
            raise ValueError("pacman is already added to window")
        if not self._check_grid_bounds(pos):
            raise ValueError(
                f"pos {pos} out of bounds for window size ({self.w}, {self.h})"
            )
        shape = load_character(png_path, scale=self.scale)
        img = mlx.mlx_new_image(self.ptr, shape.w, shape.h)
        px, py = self._align_to_grid(
            pos, (shape.w, shape.h), with_margin=True)

        speed = PACMAN_SPEED * self.scale
        animations = {
            name: Animation(frames=frames, count=len(frames))
            for name, frames in shape.animations.items()
        }
        self._pacman = Pacman(shape, pos, img, speed, animations)
        ctypes.memmove(
            img.contents.pixels,
            self._pacman.animation.frames[0],
            len(self._pacman.animation.frames[0])
            )
        mlx.mlx_image_to_window(self.ptr, img, px, py)

    def add_pacman(self, png_path: str, pos: t_point = (0, 0)) -> None:
        self.log_mssg(f"Adding pacman at {pos}", "debug")
        x = self._add_pacman(png_path, pos)
        self.log_mssg(f"Added pacman at {pos} with id {x}", "debug")

    def _add_thing(
        self,
        type: str,
        png_path: Character,
        pos: t_point = (0, 0),
    ) -> int:
        if not self._check_grid_bounds(pos):
            raise ValueError(
                f"pos {pos} out of bounds for window size ({self.w}, {self.h})"
            )

        character = load_character(png_path, scale=self.scale)
        animations: dict[str, Animation] = {
            name: Animation(frames=frames, count=len(frames))
            for name, frames in character.animations.items()
        }

        img = mlx.mlx_new_image(self.ptr, character.w, character.h)

        px, py = self._align_to_grid(
            pos, (character.w, character.h), with_margin=True)

        descriptor = -1
        obj = None
        if type == GHOST_ID:
            speed = GHOST_SPEED * self.scale
            ghost = Ghost(character, pos, img, speed, animations)
            obj = ghost
            self._ghosts[self._ghosts_len] = ghost
            descriptor = self._ghosts_len
            self._ghosts_len += 1
        if type == DOT_ID:
            dot = Dot(character, pos, img, animations)
            obj = dot
            dot.animations = animations
            self._dots[self._dots_len] = dot
            descriptor = self._dots_len
            self._dots_len += 1

        mlx.mlx_image_to_window(self.ptr, img, px, py)
        ctypes.memmove(
            img.contents.pixels,
            obj.animation.frames[0],
            len(obj.animation.frames[0])
        )

        return descriptor

    def add_ghost(self, png_path: str, pos: t_point = (0, 0)) -> int:
        self.log_mssg(f"Adding ghost at {pos}", "debug")
        x = self._add_thing(GHOST_ID, png_path, pos)
        self.log_mssg(f"Added ghost at {pos} with id {x}", "debug")
        return x

    def add_point(self, png_path: Character, pos: t_point) -> None:
        self.log_mssg(f"Adding point at {pos}", "debug")
        x = self._add_thing(DOT_ID, png_path, pos)
        self.log_mssg(f"Added point at {pos} with id {x}", "debug")
        return x

    def pacman_pos(self) -> t_point:
        return self._pacman.pos

    def ghost_pos(self, ghost_id: int) -> t_point:
        return self._ghosts[ghost_id].pos

    def is_ghost_stopped(self, ghost_id: int) -> bool:
        return self._ghosts[ghost_id].move_state == STILL

    @staticmethod
    def _get_opposite_direction(direction: str) -> int:
        move_list = {
            UP: DOWN,
            DOWN: UP,
            LEFT: RIGHT,
            RIGHT: LEFT,
        }
        return move_list.get(direction, STILL)

    @staticmethod
    def _is_direction_opposite(dir1: int, dir2: int) -> bool:
        if dir1 == UP and dir2 == DOWN:
            return True
        if dir1 == DOWN and dir2 == UP:
            return True
        if dir1 == LEFT and dir2 == RIGHT:
            return True
        if dir1 == RIGHT and dir2 == LEFT:
            return True
        return False

    @staticmethod
    def _is_direction_perpendicular(dir1: int, dir2: int) -> bool:
        if dir1 == UP or dir1 == DOWN:
            return dir2 == LEFT or dir2 == RIGHT
        if dir1 == LEFT or dir1 == RIGHT:
            return dir2 == UP or dir2 == DOWN
        return False

    @staticmethod
    def _next_cell_pos(pos: t_point, direction: str) -> t_point:
        if direction == UP:
            return (pos[X], pos[Y] - 1)
        elif direction == DOWN:
            return (pos[X], pos[Y] + 1)
        elif direction == LEFT:
            return (pos[X] - 1, pos[Y])
        elif direction == RIGHT:
            return (pos[X] + 1, pos[Y])
        else:
            raise ValueError(f"Invalid direction: {direction}")

    def _has_wall(self, pos: t_point, direction: str) -> bool:
        if not self._check_grid_bounds(pos):
            raise ValueError(
                f"pos {pos} out of bounds for window size ({self.w}, {self.h})"
            )

        cell_value = self._map[pos[Y]][pos[X]]
        if direction == UP:
            return bool(cell_value & 0b0001)
        elif direction == RIGHT:
            return bool(cell_value & 0b0010)
        elif direction == DOWN:
            return bool(cell_value & 0b0100)
        elif direction == LEFT:
            return bool(cell_value & 0b1000)
        else:
            raise ValueError(f"Invalid direction: {direction}")

    @staticmethod
    def _pixels_to_move(
        dt: float,
        speed: float,
        pixel_fraction: float
    ) -> tuple[int, float]:
        distance_to_travel = speed * dt
        pixel_fraction += distance_to_travel
        pixels_to_move = int(pixel_fraction)
        pixel_fraction -= pixels_to_move
        return pixels_to_move, pixel_fraction

    @staticmethod
    def _move_img_in_direction(
        img: 'ctypes._Pointer[mlx_image_t]',
        direction: str,
        distance: int
    ) -> None:
        instance = img.contents.instances[0]
        if direction == UP:
            instance.y -= distance
        elif direction == DOWN:
            instance.y += distance
        elif direction == LEFT:
            instance.x -= distance
        elif direction == RIGHT:
            instance.x += distance

    def _return_new_img_pos_and_rest(
        self,
        img: 'ctypes._Pointer[mlx_image_t]',
        pixels_to_move: int,
        direction: str,
        cell: t_point
    ) -> tuple[t_point, int]:

        target_abs_pos = self._align_to_grid(
            cell,
            (img.contents.width, img.contents.height),
            with_margin=True
        )

        instance = img.contents.instances[0]
        distance_to_target = (
            target_abs_pos[X] - instance.x if direction in (RIGHT, LEFT) else
            target_abs_pos[Y] - instance.y
        )
        rest = pixels_to_move - abs(distance_to_target)
        return (target_abs_pos, rest)

    def _is_pacman_reaching_next_cell(
        self,
        pacman: Pacman,
        direction: str,
        pixels_to_travel: t_point
    ) -> bool:

        dest_cell_pos = pacman.target_cell

        img_abs_pos = self._center_of_img_abs_pos(pacman.img)
        target_abs_pos = self._center_of_cell_abs_pos(dest_cell_pos)

        if direction == UP:
            return (img_abs_pos[Y] - pixels_to_travel <= target_abs_pos[Y])
        elif direction == DOWN:
            return (img_abs_pos[Y] + pixels_to_travel >= target_abs_pos[Y])
        elif direction == RIGHT:
            return (img_abs_pos[X] + pixels_to_travel >= target_abs_pos[X])
        elif direction == LEFT:
            return (img_abs_pos[X] - pixels_to_travel <= target_abs_pos[X])
        else:
            raise ValueError(f"Invalid direction: {direction}")

    def _reverse_pacman_direction(self) -> None:
        pacman = self._pacman
        opposite = self._get_opposite_direction(pacman.move_state)

        pacman.target_cell = self._next_cell_pos(pacman.target_cell, opposite)
        pacman.move_state = opposite
        pacman.move_state = opposite
        pacman.direction_queue = None

    def _move_pacman(self, direction: str) -> None:
        pacman = self._pacman

        if pacman.move_state == STILL:
            pacman.set_animation(direction)
            if self._has_wall(pacman.pos, direction):
                return
            pacman.move_state = direction
            pacman.target_cell = self._next_cell_pos(pacman.pos, direction)
            pacman.direction_queue = None

        elif self._is_direction_opposite(pacman.move_state, direction):
            self._reverse_pacman_direction()

        else:
            pacman.direction_queue = direction

    def move_pacman_up(self) -> None:
        self._move_pacman(UP)

    def move_pacman_down(self) -> None:
        self._move_pacman(DOWN)

    def move_pacman_left(self) -> None:
        self._move_pacman(LEFT)

    def move_pacman_right(self) -> None:
        self._move_pacman(RIGHT)

    def _pvlib_animate_pacman(self, _param) -> None:

        if self.game_stopped:
            return

        dt = self.ptr.contents.delta_time

        pacman = self._pacman
        instance = pacman.img.contents.instances[0]

        if pacman.move_state == STILL:
            return

        pixels_to_move, pacman.pixel_fraction = self._pixels_to_move(
            dt, pacman.speed, pacman.pixel_fraction
        )

        new_x = instance.x
        new_y = instance.y
        if pacman.move_state == UP:
            new_y -= pixels_to_move
        elif pacman.move_state == DOWN:
            new_y += pixels_to_move
        elif pacman.move_state == LEFT:
            new_x -= pixels_to_move
        elif pacman.move_state == RIGHT:
            new_x += pixels_to_move
        new_img_pos = (new_x, new_y)

        pacman.set_animation(pacman.move_state)

        if self._is_pacman_reaching_next_cell(
            pacman, pacman.move_state, pixels_to_move
        ):
            new_img_pos, rest = self._return_new_img_pos_and_rest(
                pacman.img,
                pixels_to_move,
                pacman.move_state,
                pacman.target_cell
            )
            pacman.pixel_fraction += rest
            pacman.pos = pacman.target_cell

            if pacman.direction_queue is not None:
                if not self._has_wall(pacman.pos, pacman.direction_queue):
                    pacman.move_state = pacman.direction_queue
                    pacman.direction_queue = None

            if (
                pacman.move_state != STILL and
                self._has_wall(pacman.pos, pacman.move_state)
            ):
                pacman.move_state = STILL
                pacman.set_frame(0)
                pacman.direction_queue = None
            else:
                pacman.target_cell = self._next_cell_pos(
                    pacman.pos,
                    pacman.move_state
                    )

        instance.x = new_img_pos[X]
        instance.y = new_img_pos[Y]
        pacman.update(dt)

    def _setup_ghost_animation(
            self, ghost: Ghost, pos: t_point, direction: str
            ) -> None:
        start = self._align_to_grid(
            ghost.pos, (ghost.shape.w, ghost.shape.h), with_margin=True
        )
        target = self._align_to_grid(
            pos, (ghost.shape.w, ghost.shape.h), with_margin=True
        )
        dx = target[X] - start[X]
        dy = target[Y] - start[Y]
        distance = (dx ** 2 + dy ** 2) ** 0.5
        ghost.animation_queue.append({
            "start": start,
            "target": target,
            "cell": ghost.pos,
            "elapsed": 0.0,
            "dx": dx,
            "dy": dy,
            "distance": distance,
            "direction": direction
        })
        ghost.pos = pos

    def move_ghost(self, ghost_id: int, pos: t_point) -> None:
        ghost = self._ghosts[ghost_id]

        if not self._check_grid_bounds(pos):
            raise ValueError(
                f"pos {pos} out of bounds for window size ({self.w}, {self.h})"
                )
        if ghost.pos == pos:
            raise ValueError(
                f"cant move ghost to its same location ({pos})"
            )

        current_cell = ghost.pos

        direction = None
        if pos[Y] < current_cell[Y]:
            direction = UP
        if pos[Y] > current_cell[Y]:
            direction = DOWN
        if pos[X] < current_cell[X]:
            direction = LEFT
        if pos[X] > current_cell[X]:
            direction = RIGHT

        if direction is None:
            raise ValueError(f"u cant move from {current_cell} to {pos}")
        if self._has_wall(current_cell, direction):
            raise ValueError(f"move from {current_cell} to {pos} is blocked")
        self._setup_ghost_animation(ghost, pos)

    def _pvlib_animate_ghosts(self, _param) -> None:

        if self.game_stopped:
            return

        dt = self.ptr.contents.delta_time

        for ghost in self._ghosts.values():

            try:
                animation = ghost.animation_queue[0]
            except IndexError:
                animation = None

            if animation is None:
                continue

            if animation["elapsed"] == 0.0:
                ghost.set_animation(ghost.move_state)

            animation["elapsed"] += dt

            dx = animation["dx"]
            dy = animation["dy"]
            distance = animation["distance"]
            progress = min(animation["elapsed"] * ghost.speed / distance, 1.0)
            instance = ghost.img.contents.instances[0]

            instance.x = animation["start"][X] + int(progress * dx)
            instance.y = animation["start"][Y] + int(progress * dy)

            if progress >= 1.0:
                ghost.animation_queue.popleft()
                break

    @staticmethod
    def _is_intersecting(
        img1: 'ctypes._Pointer[mlx_image_t]',
        img2: 'ctypes._Pointer[mlx_image_t]',
        forgive: int = 0
        ) -> bool:
        """ checks if 2 mlx images intersect,

        Args:
            img1 (ctypes._Pointer[mlx_image_t]): first image
            img2 (ctypes._Pointer[mlx_image_t]): second image

        Returns:
            bool: True if images intersect, False otherwise
        """
        img1_x = img1.contents.instances[0].x
        img1_y = img1.contents.instances[0].y
        img1_w = img1.contents.width
        img1_h = img1.contents.height

        img2_x = img2.contents.instances[0].x
        img2_y = img2.contents.instances[0].y
        img2_w = img2.contents.width
        img2_h = img2.contents.height

        x_overlap = max(
            0, min(img1_x + img1_w, img2_x + img2_w) -
            max(img1_x, img2_x)
            )
        y_overlap = max(
            0, min(img1_y + img1_h, img2_y + img2_h) -
            max(img1_y, img2_y)
            )
        if x_overlap > forgive and y_overlap > forgive:
            print("\033[31mDEAAD\033[0m")
        return x_overlap > forgive and y_overlap > forgive

    def _pvlib_check_hitbox(self, _param):

        if self.game_stopped:
            return

        pacman = self._pacman
        pacman_img = pacman.img

        for ghost_id in range(len(self._ghosts)):
            ghost = self._ghosts[ghost_id]
            ghost_img = ghost.img

            if self._is_intersecting(
                pacman_img, ghost_img, forgive=6*self.scale
            ):
                for ghost in self._ghosts.values():
                    ghost.animation_queue.clear()
                self.game_stopped = True

    def add_func_hook(self, func, param: Any = None, cast: bool = True):
        self.log_mssg(f"Adding function hook {func.__name__}", "debug")
        _hook = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(func)
        if cast and param is not None:
            param = ctypes.c_void_p(id(param))
        self.dont_free.append(_hook)
        self.dont_free.append(param)
        mlx.mlx_loop_hook(self.ptr, _hook, param)
        self.log_mssg(f"Added function hook {func.__name__}", "debug")

    def add_key_hook(self, func, param: Any = None, cast: bool = True):
        self.log_mssg(f"Adding key hook {func.__name__}", "debug")
        _hook = mlx_keyfunc(func)
        if cast and param is not None:
            param = ctypes.c_void_p(id(param))
        self.dont_free.append(_hook)
        self.dont_free.append(param)
        mlx.mlx_key_hook(self.ptr, _hook, param)
        self.log_mssg(f"Added key hook {func.__name__}", "debug")

    def _hook_alpha(self, _param) -> None:
        for i in range(26):
            print(chr(ord("a") + i), end="")
        print()

    def _hook_nums(self, _param) -> None:
        for i in range(26):
            print(i, end="")
        print()

    def _hook_closer(self, _param) -> None:
        mlx.mlx_close_window(self.ptr)

    def run(self):
        self.add_func_hook(self._pvlib_animate_pacman)
        self.add_func_hook(self._pvlib_animate_ghosts)
        self.add_func_hook(self._pvlib_check_hitbox)
        mlx.mlx_loop(self.ptr)

    def close(self):
        mlx.mlx_close_window(self.ptr)
