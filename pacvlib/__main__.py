import sys
import time
from pacvlib.Window import (
    Window,
    X,
    Y,
    W,
    H,
    MLX_KEY_UP,
    MLX_KEY_DOWN,
    MLX_KEY_LEFT,
    MLX_KEY_RIGHT,
    MLX_PRESS,
    MLX_RELEASE,
    MLX_REPEAT,
)
from pacvlib.libmlx import MLX_KEY_TAB

# example to test visualizer with
map_string: list[str] = open("pacvlib/maze_example.txt").readlines()

map_example: list[list[int]] = []
for line in map_string:
    line_ints: list[int] = []
    for c in line.strip():
        line_ints.append(int(c, 16))
    map_example.append(line_ints)


def _mlx_loop_hook(mlx_ptr):
    return
    time.sleep(0.5)
    for mob_id, mob in window.mobs.items():
        x, y = mob.pos
        new_x = (x + 1) % window.w
        window.move_mob(mob_id, (new_x, y))


def main() -> None:
    window = Window(
        map_w=len(map_example[0]),
        map_h=len(map_example),
        cell_size=36,
        wall_size=4,
        scale=2,
        title=b"pacman",
        resize=False,
        with_menu=True,
        margin=(100, 100)
        )

    window.draw_map(map_example)

    ghost_pos = (0, 0)
    pacman_pos = (6, 4)
    ghost = window.add_mob("assets/ghosty.png", ghost_pos)
    pacman = window.add_mob("assets/pacman.png", pacman_pos)

    for y in range(window.h):
        for x in range(window.w):
            window.add_point("assets/point.png", (x, y))

    window.draw_line((3, 7), (1, 4), 0xff0000ff)

    target = ghost

    def on_key(keydata, _param):

        try:
            # logging key events
            if keydata.action == MLX_PRESS:
                sys.stderr.write(f"Key pressed: {keydata.key}\n")
            if keydata.action == MLX_RELEASE:
                sys.stderr.write(f"Key released: {keydata.key}\n")
            if keydata.action == MLX_REPEAT:
                sys.stderr.write(f"Key repeated: {keydata.key}\n")

            if keydata.key == MLX_KEY_TAB:
                if keydata.action == MLX_PRESS:
                    nonlocal target
                    if target == ghost:
                        target = pacman
                    else:
                        target = ghost

            if keydata.key == MLX_KEY_UP:
                if keydata.action == MLX_PRESS:
                    pos = window.mob_pos(target)
                    window.move_mob(target, (pos[X], pos[Y] - 1))

            if keydata.key == MLX_KEY_DOWN:
                if keydata.action == MLX_PRESS:
                    pos = window.mob_pos(target)
                    window.move_mob(target, (pos[X], pos[Y] + 1))

            if keydata.key == MLX_KEY_RIGHT:
                if keydata.action == MLX_PRESS:
                    pos = window.mob_pos(target)
                    window.move_mob(target, (pos[X] + 1, pos[Y]))

            if keydata.key == MLX_KEY_LEFT:
                if keydata.action == MLX_PRESS:
                    pos = window.mob_pos(target)
                    window.move_mob(target, (pos[X] - 1, pos[Y]))
        except Exception as e:
            print(f"\033[91mError: {e}\033[0m")

    window.add_key_hook(on_key)
    window.run()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(e)
