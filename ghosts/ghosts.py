from typing import List, Tuple, Any
from abc import ABC, abstractmethod
from heapq import heappop, heappush
import time
from .pathfinding import PathFinding

class ghost(ABC, PathFinding):
    # abstract class for all ghost in the game so the abstract method must be implemented for each ghost :)
    def __init__(self) -> None:
        self.mlximg: Any = None
        self.grid_pos: Tuple[int, int] = (0, 0) # position of the ghost in maze grid
        # before we calculate the width and height of the cell
        # to centering the ghost inside cell
        self.pixel_pos: Tuple[float, float] = (0, 0) # position of the ghost in mlx window
        self.speed: int = 100
        self.path: List[Tuple[int, int]] = [] # each time pacman change his position i change the ghost path
        self.target_obj = None # assign the target object that must ghost find them in the game
                                # must be the player pacman object

    def _calculate_new_pixel_pos(self, new_grid_pos: Tuple[int, int],
                                 cell_width: int, cell_height: int) -> Tuple[int, int]:
        new_pixel_pos: Tuple[int, int]
        x, y = new_grid_pos
        if (x > self.grid_pos[0]):
            px = (x - self.grid_pos[0]) * cell_width
        else:
            px = (self.grid_pos[0] - x) * cell_width

        if (y > self.grid_pos[1]):
            py = (y - self.grid_pos[1]) * cell_height
        else:
            py = (self.grid_pos[1] - y) * cell_height

        return (px, py)

    def _move_toward(self, new_pos: Tuple[float, float]) -> None:
        # this function called from mlx_loop_hock each frame he move the ghost one step forward
        # this function calculate direction of ghost to the target position and then move them by constant speed :)

        # the direction of the ghost is how much i need to move in x and in y at each time :)

        sx = abs(new_pos[0] - self.pixel_pos[0])
        sy = abs(new_pos[1] - self.pixel_pos[1])

        step = max(sx, sy)

        dx = sx / step
        dy = sy / step

        new_pos_x = self.pixel_pos[0] + dx * self.speed
        new_pos_y = self.pixel_pos[1] + dy * self.speed

        self.pixel_pos = (new_pos_x, new_pos_y)

        # take the mlximg and assign to them new coordinate x,y :)
        # self.mlximg.contents.instances[0].x = round(new_pos_x)
        # self.mlximg.contents.instances[0].y = round(new_pos_y)

    def _is_ghostarea_body_entred(self, body: Any, body_width: int, body_height: int, r: int) -> bool:
        # the body is must be an object with x and y coordinate to check his position with the ghost area
        if (body.x + (body_width // 2) >= self.pixel_pos[0] - r and
            body.x - (body_width // 2) <= self.pixel_pos[0] + r and
            body.y + (body_height // 2) >= self.pixel_pos[1] - r and
            body.y - (body_height // 2) <= self.pixel_pos[1] + r):
            return True
        return False

    @abstractmethod
    def _get_path_to_body(self, map: List[List[int]], body: Any) -> None:
        pass
