from typing import List, Tuple, Any
from abc import ABC, abstractmethod
from heapq import heappop, heappush
import time

class ghost(ABC):
    # abstract class for all ghost in the game so the abstract method must be implemented for each ghost :)
    def __init__(self) -> None:
        self.mlximg: Any = None
        self.grid_pos: Tuple[int, int] = (0, 0) # position of the ghost in maze grid
        # before we calculate the width and height of the cell
        # to centering the ghost inside cell
        self.pixel_pos: Tuple[float, float] = (0, 0) # position of the ghost in mlx window
        self.speed: int = 100

        # target enmey if
        # global variable assign the target object to it to make the ghost follow this object and when it enter ghost area detect them and follow them :)
        # self.target_obj = None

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

    def _common_prefix_length(self, queue: List[List[Tuple[int, int]]]) -> List[Tuple[int, int]]:
        # if every path in the open set must pass through the same next k nodes, those k steps are the optimal first k steps regardless of which path ultimately wins
        prefix_path: List[Tuple[int, int]] = []
        prefix_length = 0
        for cell, i in zip(queue[0], range(len(queue[0]))):
            if (not all([len(path) > i for path in queue])):
                break
            if (all([path[i] == cell for path in queue])):
                prefix_path.append(queue[0][i])
                prefix_length += 1
            else:
                break

        if (prefix_length > 1):
            print("prefix length is : ", prefix_length)
            print("prefix path is : ", prefix_path)
            return prefix_path

        return []


    def _path_to_object(self, obj: Any, map: List[List[int]]) -> List[Tuple[int, int]]:
        queue: List[Tuple[int, List[Tuple[int, int]]]] = []
        best_path: List[Tuple[int, int]] = []

        start_time = time.perf_counter()
        queue.append((0, [(self.grid_pos[0], self.grid_pos[1])]))

        while queue:
            best_path = self._common_prefix_length([path[1] for path in queue])
            if (best_path):
                break
            _, curr_path = heappop(queue)
            last_node = curr_path[-1]

            if (last_node == (obj.x, obj.y)):
                best_path = curr_path
                break

            neighbors = [(3, last_node[0] + 1, last_node[1]),
                         (1, last_node[0] - 1, last_node[1]),
                         (0, last_node[0], last_node[1] + 1),
                         (2, last_node[0], last_node[1] - 1)]

            if ((obj.x, obj.y) in [(x, y) for _, x, y in neighbors]):
                heappush(queue, (_, curr_path + [(obj.x, obj.y)]))

            for neigh in neighbors:
                shift, x, y = neigh
                if (x < 0 or x >= len(map[0]) or y < 0 or y >= len(map)): # if the cell outside the maze skip them :)
                    continue
                if ((map[y][x] >> 4) & 1) or ((map[y][x] >> shift) & 1): # if the wall is closed or the cell is visited skip them :)
                    continue
                fx = abs(x - obj.x) + abs(y - obj.y) + len(curr_path)

                heappush(queue, (fx, curr_path + [(x, y)]))
                map[y][x] |= (1 << 4)

        end_time = time.perf_counter()

        print("")
        for y in range(len(map)):
            for x in range(len(map[y])):
                if ((x, y) == (obj.x, obj.y)):
                    print("\033[42m E \033[49m", end="")
                elif ((x, y) == (self.grid_pos[0], self.grid_pos[1])):
                    print("\033[43m S \033[49m", end="")
                elif ((x, y) in best_path):
                    print("\033[46m   \033[49m", end="")
                elif ((map[y][x] >> 4) & 1):
                    print("\033[45m   \033[49m", end="")

                else:
                    if ((map[y][x] << 4) == 0b11110000):
                        print("\033[41m . \033[49m", end="")
                    else:
                        print("\033[47m . \033[49m", end="")
            print("")
        print()

        print("time for performence: ", end_time - start_time)

        return best_path


    @abstractmethod
    def _get_path_to_body(self, map: List[List[int]], player: Any) -> List[Tuple[int, int]]:
        pass

    # @abstractmethod
    def _get_next_cell_to_body(self, map: List[List[int]], player: Any) -> List[Tuple[int, int]]:
        # this function called each time and it get the next cell to the player direction
        # it run dijkstra on the map and when all paths in the queue start from the same point
        # mean this point is the only cell that the ghost start from it so we return them :)
        queue: List[Tuple[int, List[Tuple[int, int]]]] = []

        queue.append((0, [(self.grid_pos[0], self.grid_pos[1])]))
        best_path: List[Tuple[int, int]] = []

        while (queue):
            # print(len(queue))
            # if (len(queue) == 1 and len(queue[0][1]) > 1):
            #     best_path = queue[0][1]
            #     print("find single point that all paths start form ")
            #     break

            chunk_len = 0
            # for i in range(len(queue)):
            #     for j in range(0, len(queue[i][1])):
            #         # print(queue[0][1][j])
            #         # if all([tup for tup in queue for col in tup[1]]):
            #         #     pass
            #         # print(queue[i][1][j])

            cost, curr_path = heappop(queue)

            last_cell = curr_path[-1]
            ex, ey = last_cell

            # check if the last cell is the target cell that i wanna to move ghost to it
            if (ex == player.x and ey == player.y):
                best_path = curr_path
                break


            # list of tuple each tuple contain shift and next_cell coordinate
            neighbors = [(3, ex + 1, ey), (1, ex - 1, ey), (0, ex, ey + 1), (2, ex, ey - 1)]

            # we mark the cell is visited by make the bit index 5 from LSB 1 this mean it's visited :)
            for neigh in neighbors:
                shift, x, y = neigh

                if (x >= 0 and y >= 0 and x < len(map[0]) and y < len(map)):
                    # it's valid coordinate inside the range of the map :)

                    # check if the cell is visited or no
                    # 0001 0000 >> 4 => 0000 0001 & 1 => 00000001 mean true :) mean the cell was visited :)
                    if ((map[y][x] >> 4) & 1):
                        continue

                    if (not (map[y][x] >> shift) & 1):

                        heappush(queue, (cost + 1, curr_path + [(x, y)]))
                        map[y][x] |= (1 << 4)
                        # the cell is open from the direction that i wanna enter from :)

        print("the best path is", best_path)

        # visual on terminalllll
        print("")
        for y in range(len(map)):
            for x in range(len(map[y])):
                if ((x, y) == (player.x, player.y)):
                    print("\033[42m E \033[49m", end="")
                elif ((x, y) == (self.grid_pos[0], self.grid_pos[1])):
                    print("\033[43m S \033[49m", end="")
                elif ((x, y) in best_path):
                    print("\033[46m   \033[49m", end="")
                elif ((map[y][x] >> 4) & 1):
                    print("\033[45m   \033[49m", end="")
                else:
                    if ((map[y][x] << 4) == 0b11110000):
                        print("\033[41m . \033[49m", end="")
                    else:
                        print("\033[47m . \033[49m", end="")
            print("")
        print()
        return best_path
