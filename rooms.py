import random
from config import COLS, ROWS


def _empty_room():
    grid = [["." for _ in range(COLS)] for _ in range(ROWS)]
    for r in range(ROWS):
        grid[r][0] = "#"
        grid[r][COLS - 1] = "#"
    for c in range(COLS):
        grid[0][c] = "#"
        grid[ROWS - 1][c] = "#"

    mid_r = ROWS // 2
    mid_c = COLS // 2
    for dr in (-1, 0, 1):
        grid[mid_r + dr][0] = "."
        grid[mid_r + dr][COLS - 1] = "."
    for dc in (-1, 0, 1):
        grid[0][mid_c + dc] = "."
        grid[ROWS - 1][mid_c + dc] = "."
    return grid


def _carve_pillars(grid, coords):
    for r, c in coords:
        if 1 <= r < ROWS - 1 and 1 <= c < COLS - 1:
            grid[r][c] = "#"


def _clear_doors(grid):
    mid_r = ROWS // 2
    mid_c = COLS // 2
    for dr in (-2, -1, 0, 1, 2):
        for dc in (1, 2, COLS - 3, COLS - 2):
            if 0 <= mid_r + dr < ROWS and 0 <= dc < COLS:
                grid[mid_r + dr][dc] = "."
    for dc in (-2, -1, 0, 1, 2):
        for dr in (1, 2, ROWS - 3, ROWS - 2):
            if 0 <= dr < ROWS and 0 <= mid_c + dc < COLS:
                grid[dr][mid_c + dc] = "."


def rrandomroom(room_type: int = 1):
    grid = _empty_room()

    if room_type == 1:
        pattern = random.choice(["pillars", "rooms", "cross", "open"])
        if pattern == "pillars":
            coords = [(r, c) for r in (3, ROWS - 4) for c in range(4, COLS - 4, 4)]
            _carve_pillars(grid, coords)
        elif pattern == "rooms":
            for r in range(3, 6):
                grid[r][7] = "#"
                grid[r][COLS - 8] = "#"
            for r in range(ROWS - 6, ROWS - 3):
                grid[r][7] = "#"
                grid[r][COLS - 8] = "#"
        elif pattern == "cross":
            mid_r, mid_c = ROWS // 2, COLS // 2
            for c in range(5, 9):
                grid[mid_r - 3][c] = "#"
                grid[mid_r + 3][c] = "#"
            for c in range(COLS - 9, COLS - 5):
                grid[mid_r - 3][c] = "#"
                grid[mid_r + 3][c] = "#"
    elif room_type == 2:
        mid_r, mid_c = ROWS // 2, COLS // 2
        for dr in (-2, 2):
            for dc in (-2, 2):
                grid[mid_r + dr][mid_c + dc] = "#"
    elif room_type == 3:
        coords = [(r, c) for r in (2, ROWS - 3) for c in (5, 10, COLS - 11, COLS - 6)]
        _carve_pillars(grid, coords)

    _clear_doors(grid)
    return ["".join(row) for row in grid]
