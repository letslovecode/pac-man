from typing import List, Tuple, Any
from heapq import heappop, heappush
from .ghosts import ghost

class Blinky(ghost):
    def __init__(self) -> None:
        super().__init__()

    def _get_path_to_body(self, map: List[List[int]], body: Any) -> None:
        self.path = self._a_start_shortest_path(map,
                                                (self.grid_pos[0], self.grid_pos[1]),
                                                (body.x, body.y))
