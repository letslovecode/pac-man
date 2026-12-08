import sys
import ctypes
from .libmlx import (
    mlx,
    mlx_image_t,
    mlx_keyfunc,
    MLX_PRESS,
    MLX_RELEASE,
    MLX_REPEAT,
    MLX_KEY_UP,
    MLX_KEY_DOWN,
    MLX_KEY_LEFT,
    MLX_KEY_RIGHT
    )
from .ShapeMod import shapeload, Shape
from typing import Any

enable_logging = True
logger = sys.stderr.write

def log_mssg(message: str, title: str) -> None:
    if enable_logging:
        logger(f"[{title}] {message}\n")

X = 0
Y = 1
W = 0
H = 1

# constants
MOB_ID = 1
DOT_ID = 2
BIG_POING_ID = 3

BG_Z = 0
FRAME_Z = 1
MENU_Z = 1
DOT_Z = 2
MOB_Z = 3
PACMAN_Z = 4
WALLS_Z = 5
FRAME_DEBUG_Z = 6

# types
t_point = tuple[int, int]
t_size = tuple[int, int]


def print_shape(shape: Shape):
    for y in range(shape.height):
        for x in range(shape.width):
            idx = y * 4 * shape.height + x * 4
            byte = shape.pixels[idx]
            dot = "  " if byte == 0 else "##"
            print(dot, end="")
        print()


class Thing:
    def __init__(
            self,
            shape: Shape,
            pos: t_point,
            img: "ctypes._Pointer[mlx_image_t]",
            ) -> None:
        self.shape: Shape = shape
        self.img: "ctypes._Pointer[mlx_image_t]" = img
        self.pos: t_point = pos


class Mob(Thing):
    def __init__(
            self,
            shape: Shape,
            pos: t_point,
            img: "ctypes._Pointer[mlx_image_t]",
    ) -> None:
        super().__init__(shape, pos, img)
        self.animation: dict[str, Any] | None = None


class Dot(Thing):
    def __init__(
            self,
            shape: Shape,
            pos: t_point,
            img: "ctypes._Pointer[mlx_image_t]",
    ) -> None:
        super().__init__(shape, pos, img)
        self.enabled: bool = True


class Window:
    def __init__(
            self,
            map_w: int = 16,
            map_h: int = 8,
            cell_size: int = 48,
            wall_size: int = 20,
            scale: int = 2,
            margin: t_size = (64, 64),
            title: bytes = b"package manager",
            resize: bool = False,
            with_menu: bool = True,
            ) -> None:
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
            self.menu_size[H] * self.scale
        )
        self.space *= self.scale
        self.abs_cell_size *= self.scale
        self.abs_wall_size *= self.scale

        # frame sizing
        self.abs_frame_w: int = ((self.abs_wall_size + self.abs_cell_size) * self.w + self.abs_wall_size)
        self.abs_frame_h: int = ((self.abs_wall_size + self.abs_cell_size) * self.h + self.abs_wall_size)

        # abs pos
        abs_w = ((self.abs_wall_size + self.abs_cell_size) * self.w + self.abs_wall_size) + margin[W] * 2 + self.space +  self.menu_size[W]
        abs_h = max(
            ((self.abs_wall_size + self.abs_cell_size) * self.h + self.abs_wall_size) + margin[H] * 2,
            self.menu_size[H] + margin[H] * 2
        )
        self.abs_w: int = abs_w
        self.abs_h: int = abs_h
        self.dont_free: list[Any] = []

        # menu pos
        self.menu_pos = (
            self.margin[W] + self.abs_frame_w + self.space,
            self.margin[H]
        )

        self.ptr = mlx.mlx_init(
            self.abs_w,
            self.abs_h,
            title,
            resize
            )

        # backgound image
        self.img_bg = mlx.mlx_new_image(self.ptr, self.abs_w, self.abs_h)
        if not self.img_bg:
            raise RuntimeError("Image allocation failed")
        self._fill_image(self.img_bg, 0x0a0a0aff)
        mlx.mlx_image_to_window(self.ptr, self.img_bg, 0, 0)
        self.img_bg.contents.instances[0].z = BG_Z

        # frame image
        self.img_frame = mlx.mlx_new_image(self.ptr, self.abs_frame_w, self.abs_frame_h)
        if not self.img_frame:
            raise RuntimeError("Image allocation failed")
        mlx.mlx_image_to_window(self.ptr, self.img_frame, margin[W], margin[H])
        self.img_frame.contents.instances[0].z = FRAME_Z

        self.img_frame_debug = mlx.mlx_new_image(self.ptr, self.abs_frame_w, self.abs_frame_h)
        if not self.img_frame_debug:
            raise RuntimeError("Image allocation failed")
        mlx.mlx_image_to_window(self.ptr, self.img_frame_debug, margin[W], margin[H])
        self.img_frame_debug.contents.instances[0].z = FRAME_DEBUG_Z

        # menu image
        if with_menu:
            self.img_menu = mlx.mlx_new_image(self.ptr, self.menu_size[W], self.menu_size[H])
            if not self.img_menu:
                raise RuntimeError("Image allocation failed")
            self._fill_image(self.img_menu, 0x3939A9ff)
            mlx.mlx_image_to_window(self.ptr, self.img_menu, self.menu_pos[X], self.menu_pos[Y])
            self.img_menu.contents.instances[0].z = MENU_Z

        self.mobs: dict[int, Mob] = {}
        self.mobs_len: int = 0

        self.dots: dict[int, Dot] = {}
        self.dots_len: int = 0

    def _check_bounds(
            self,
            x: int,
            y: int
            ) -> bool:
        if x < 0 or x >= self.w:
            return False
        if y < 0 or y >= self.h:
            return False
        return True

    def _gridify(
            self,
            wall_color: int = 0x444480ff,
            cell_color: int = 0x202020ff
            ) -> None:
        img = self.img_frame
        wall_size = self.abs_wall_size
        cell_size = self.abs_cell_size

        wall_byte = wall_color.to_bytes(4, "big")
        cell_byte = cell_color.to_bytes(4, "big")

        wall_bytes = wall_byte * wall_size
        cell_bytes = cell_byte * cell_size

        row_edge = (
            (wall_bytes + wall_byte * cell_size) * self.w
            + wall_bytes
        ) * self.abs_wall_size

        row_cell = (
            (wall_bytes + cell_bytes) * self.w
            + wall_bytes
        ) * self.abs_cell_size

        buffer = (row_edge + row_cell) * self.h + row_edge
        # horizental grid
        ctypes.memmove(img.contents.pixels, buffer, len(buffer))

    def draw_map(
            self,
            map: list[list[int]],
            cell_color = 0x000000ff,
            wall_color=0x3939A9ff,
            blocked_cell_color = 0x8080ffff
            ) -> None:

        map_w = len(map[X])
        map_h = len(map)
        img = self.img_frame

        if map_w != self.w or map_h != self.h:
            raise ValueError(f"Map size ({map_w}, {map_h}) does not match window size ({self.w}, {self.h})")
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
            ((corner_bytes + wall_bytes) * self.w + corner_bytes) * self.abs_wall_size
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
                    cell & 0b110 or
                    (right_cell != -1 and right_cell & 0b0100) or
                    (buttom_cell != -1 and buttom_cell & 0b0010)
                    ):
                    lower_buff.extend(corner_bytes)
                else:
                    lower_buff.extend(null_corner_bytes)


            buffer.extend(center_buff * cell_size)
            buffer.extend(lower_buff * wall_size)

        ctypes.memmove(img.contents.pixels, bytes(buffer), len(buffer))

    @staticmethod
    def _fill_image(
        img: ctypes._Pointer[mlx_image_t], color: int
        ):
        size = img.contents.width * img.contents.height
        buffer = color.to_bytes(4, "big") * size
        ctypes.memmove(img.contents.pixels, buffer, size * 4)

    @staticmethod
    def _draw_line(
            img: ctypes._Pointer[mlx_image_t],
            a: t_point,
            b: t_point,
            color: int
            ) -> None:

        pixel_bytes = color.to_bytes(4, "big")
        img_ptr = ctypes.addressof(img.contents.pixels.contents)

        start = a
        end = b

        size = max(
            abs(end[X] - start[X]),
            abs(end[Y] - start[Y])
        )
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
            color: int = 0xffffffff,
            ) -> None:
        """ draws line from point a to b,
        this is a very slow methode and should be used when debugging only

        Args:
            img (ctypes._Pointer[mlx_image_t]): poiter to image to draw into
            a (tuple[int, int]): start point
            b (tuple[int, int]): end point
            color (int): line color
        """

        log_mssg(f"Drawing line from {a} to {b} with color {color:#010x}", "debug")
        if (a[X] >= self.w or a[X] < 0 or
            a[Y] >= self.h or a[Y] < 0):
            raise ValueError(f"drawing line error: point {a} out of frame")
        if (b[X] >= self.w or b[X] < 0 or
            b[Y] >= self.h or b[Y] < 0):
            raise ValueError(f"drawing line error: point {b} out of frame")


        a = self._snap_to_frame_grid(a, (0, 0))
        b = self._snap_to_frame_grid(b, (0, 0))
        img = self.img_frame_debug
        self._draw_line(img, a, b, color)
        log_mssg(f"Drew line from {a} to {b} with color {color:#010x}", "debug")

    def _frame_abs_pos(
            self,
            pos: t_point,
            with_margin: bool = False
            ) -> t_point:
        abs_pos = (
            pos[X] * (
                self.abs_wall_size + self.abs_cell_size) +
                self.abs_wall_size,
            pos[Y] * (
                self.abs_wall_size + self.abs_cell_size) +
                self.abs_wall_size
        )
        if with_margin:
            abs_pos = (
                abs_pos[X] + self.margin[X],
                abs_pos[Y] + self.margin[Y]
            )
        return abs_pos

    def _snap_to_frame_grid(
            self,
            pos: t_point,
            size: t_size,
            abs_pos: bool = False,
            with_margin: bool = False
            ) -> t_point:
        if not abs_pos:
            pos = self._frame_abs_pos(pos, with_margin)
        offsetx = (self.abs_cell_size) - size[W]
        offsety = (self.abs_cell_size) - size[H]
        return (
            pos[X] + offsetx // 2,
            pos[Y] + offsety // 2
        )

    def _add_thing(
            self,
            type: str,
            png_path: Shape,
            pos: t_point = (0, 0),
            ) -> int:
        if not self._check_bounds(pos[X], pos[Y]):
            raise ValueError(f"Position {pos} out of bounds for window size ({self.w}, {self.h})")
        shape = shapeload(png_path, scale=self.scale)
        img = mlx.mlx_new_image(self.ptr, shape.w, shape.h)
        ctypes.memmove(img.contents.pixels, shape.pixels[X], len(shape.pixels[X]))
        px, py = self._snap_to_frame_grid(pos, (shape.w, shape.h), with_margin = True)
        mlx.mlx_image_to_window(self.ptr, img, px, py)

        z = 0
        descriptor = -1
        if type == MOB_ID:
            self.mobs_len += 1
            self.mobs[self.mobs_len] = Mob(shape, pos, img)
            z = MOB_Z
            descriptor =  self.mobs_len
        if type == DOT_ID:
            self.dots_len += 1
            self.dots[self.dots_len] = Dot(shape, pos, img)
            z = DOT_Z
            descriptor = self.dots_len


        img.contents.instances[0].z = z
        return descriptor

    def add_mob(
            self, png_path: Shape, pos: t_point = (0, 0)
            ) -> int:
        log_mssg(f"Adding mob at {pos}", "debug")
        x = self._add_thing(MOB_ID, png_path, pos)
        log_mssg(f"Added mob at {pos} with id {x}", "debug")
        return x

    def add_point(
            self, png_path: Shape, pos: t_point
            ) -> None:
        log_mssg(f"Adding point at {pos}", "debug")
        x = self._add_thing(DOT_ID, png_path, pos)
        log_mssg(f"Added point at {pos} with id {x}", "debug")
        return x

    def move_mob(
            self, mob_id: int, pos: t_point
            ) -> None:
        mob = self.mobs[mob_id]

        if mob.animation is not None:
            return

        if not self._check_bounds(pos[X], pos[Y]):
            raise ValueError(f"Position {pos} out of bounds for window size ({self.w}, {self.h})")

        instance = mob.img.contents.instances[0]

        target = self._snap_to_frame_grid(
            pos,
            (mob.shape.w, mob.shape.h),
            with_margin=True
        )

        mob.animation = {
            "start": (instance.x, instance.y),
            "target": target,
            "cell": pos,
            "elapsed": 0.0,
        }

        return
        log_mssg(f"Moving mob {mob_id} to {pos}", "debug")
        mob.pos = pos
        px, py = self._snap_to_frame_grid(pos, (mob.shape.w, mob.shape.h), with_margin=True)
        log_mssg(f"Moving mob {mob_id} to abs pos {px}, {py}", "debug")
        mob.img.contents.instances[0].x = px
        mob.img.contents.instances[0].y = py
        log_mssg(f"Moved mob {mob_id} to {pos}", "debug")

    def _animate_mobs(
            self, _param
            ) -> None:
        dt = self.ptr.contents.delta_time
        duration = 0.10

        for mob in self.mobs.values():
            animation = mob.animation
            if animation is None:
                continue

            animation["elapsed"] += dt
            progress = min(animation["elapsed"] / duration, 1.0)
            start_x, start_y = animation["start"]
            target_x, target_y = animation["target"]

            instance = mob.img.contents.instances[0]
            instance.x = round(start_x + (target_x - start_x) * progress)
            instance.y = round(start_y + (target_y - start_y) * progress)

            if progress >= 1.0:
                mob.pos = animation["cell"]
                mob.animation = None

    def mob_pos(
            self, mob_id: int
            ) -> t_point:
        mob = self.mobs[mob_id]
        return mob.pos

    def add_func_hook(
            self, func
            ):
        _hook = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(func)
        self.dont_free.append(_hook)
        mlx.mlx_loop_hook(self.ptr, _hook, self.ptr)

    def add_key_hook(
            self, func
            ):
        _hook = mlx_keyfunc(func)
        self.dont_free.append(_hook)
        mlx.mlx_key_hook(self.ptr, _hook, self.ptr)

    def run(self):
        self.add_func_hook(self._animate_mobs)
        mlx.mlx_loop(self.ptr)
