from heapq import heappop, heappush
from typing import List, Tuple
from time import perf_counter
from abc import ABC, abstractmethod



class PathFinding:
    def __init__(self) -> None:
        self.path: List[Tuple] = []

    @staticmethod
    def _manhattan_distance(start: Tuple[int, int], end: Tuple[int, int]) -> int:
        return abs(end[0] - start[0]) + abs(end[1] - start[1])

    @staticmethod
    def _get_cell_neighbors(cell: Tuple[int, int]) -> List[Tuple[int, int]]:
        return [(cell[0], cell[1] + 1),
                (cell[0] - 1, cell[1]),
                (cell[0], cell[1] - 1),
                (cell[0] + 1, cell[1])]

    @staticmethod
    def _common_prefix_length(paths: List[List[Tuple[int, int]]]) -> List[Tuple[int, int]]:
        # if every path in the open set must pass through the same next k nodes, those k steps are the optimal first k steps regardless of which path ultimately wins
        prefix_path: List[Tuple[int, int]] = []
        for cell, i in zip(paths[0], range(len(paths[0]))):
            if (not all([len(path) > i for path in paths]) or
                not all([path[i] == cell for path in paths])):
                break
            prefix_path.append(paths[0][i])
        if (len(prefix_path) > 1):
            print("prefix path is : ", prefix_path)
            return prefix_path
        return []

    @classmethod
    def _a_start_shortest_path(cls,
            map: List[List[int]],
            start: Tuple[int, int],
            end: Tuple[int, int],
            full_path: bool = True
            ) -> List[Tuple[int, int]]:

        shortest_path: List[Tuple[int, int]] = []

        if (start[0] < 0 or start[1] < 0 or
            start[0] >= len(map[0]) or
            start[1] >= len(map) or
            end[0] < 0 or end[1] < 0 or
            end[0] >= len(map[0]) or
            end[1] >= len(map)): # mean the start or end points is out of map zone
            return []

        if (map[start[1]][start[0]] == 0b1111 or
            map[end[1]][end[0]] == 0b1111): # mean the cell walls is closed
            print("no path between start to the end")
            return []

        queue: List[Tuple[int, List[Tuple[int, int]]]] = []
        queue.append((0, [(start[0], start[1])]))

        start_time = perf_counter()

        while queue:
            cost, curr_path = heappop(queue)
            last_node = curr_path[-1]

            if not full_path:
                shortest_path = cls._common_prefix_length(
                    [curr_path] + [path[1] for path in queue]
                )
                if (shortest_path):
                    break

            if (last_node == end):
                shortest_path = curr_path
                break

            neighbors = cls._get_cell_neighbors(last_node)

            if (end in [(x, y) for x, y in neighbors]):
                heappush(queue, (cost, curr_path + [end]))
                continue

            for neigh, shift in zip(neighbors, range(len(neighbors))):
                x, y = neigh
                if (x < 0 or x >= len(map[0]) or y < 0 or y >= len(map)): # if the cell outside the maze skip them :)
                    continue
                if ((map[y][x] >> 4) & 1) or ((map[y][x] >> shift) & 1): # if the wall is closed or the cell is visited skip them :)
                    continue

                # f(x) = g(x) + h(x)
                g = len(curr_path)
                h = cls._manhattan_distance((x, y), end)
                heappush(queue, (g + h, curr_path + [(x, y)]))
                map[y][x] |= (1 << 4)

        end_time = perf_counter()

        print("")
        for y in range(len(map)):
            for x in range(len(map[y])):
                if ((x, y) == end):
                    print("\033[42m E \033[49m", end="")
                elif ((x, y) == start):
                    print("\033[43m S \033[49m", end="")
                elif ((x, y) in shortest_path):
                    print("\033[46m   \033[49m", end="")
                elif ((map[y][x] >> 4) & 1):
                    print("\033[45m   \033[49m", end="")

                else:
                    if ((map[y][x] << 4) == 0b11110000):
                        print("\033[41m . \033[49m", end="")
                    else:
                        print("\033[47m . \033[49m", end="")
            print("")

        print("excution time : ", end_time - start_time)
        return shortest_path
    
