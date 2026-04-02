"""
puzzle.py — pure logic for the 15-puzzle (пятнашки).

Board state: flat list[int] of length 16, where 0 = blank tile.
Index i maps to row i // 4, column i % 4.
"""

from __future__ import annotations

import random


class Board:
    SIZE = 4
    TILES = SIZE * SIZE  # 16
    GOAL: list[int] = list(range(1, TILES)) + [0]  # [1,2,...,15,0]

    def __init__(self, tiles: list[int] | None = None) -> None:
        if tiles is None:
            self.tiles: list[int] = self.GOAL[:]
        else:
            if len(tiles) != self.TILES:
                raise ValueError(f"tiles must have {self.TILES} elements")
            self.tiles = tiles[:]

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------

    def get(self, row: int, col: int) -> int:
        return self.tiles[row * self.SIZE + col]

    def blank_pos(self) -> tuple[int, int]:
        """Return (row, col) of the blank tile (0)."""
        idx = self.tiles.index(0)
        return idx // self.SIZE, idx % self.SIZE

    # ------------------------------------------------------------------
    # State checks
    # ------------------------------------------------------------------

    def is_solved(self) -> bool:
        return self.tiles == self.GOAL

    # ------------------------------------------------------------------
    # Moves
    # ------------------------------------------------------------------

    # Direction semantics: "up" means the blank moves UP,
    # so the tile directly ABOVE the blank slides DOWN into the blank.

    _DELTA: dict[str, tuple[int, int]] = {
        "up":    (-1,  0),
        "down":  ( 1,  0),
        "left":  ( 0, -1),
        "right": ( 0,  1),
    }

    def can_move(self, direction: str) -> bool:
        br, bc = self.blank_pos()
        dr, dc = self._DELTA[direction]
        tr, tc = br + dr, bc + dc
        return 0 <= tr < self.SIZE and 0 <= tc < self.SIZE

    def move(self, direction: str) -> bool:
        """Apply move in-place. Return True on success, False if illegal."""
        if not self.can_move(direction):
            return False
        br, bc = self.blank_pos()
        dr, dc = self._DELTA[direction]
        tr, tc = br + dr, bc + dc
        bi = br * self.SIZE + bc
        ti = tr * self.SIZE + tc
        self.tiles[bi], self.tiles[ti] = self.tiles[ti], self.tiles[bi]
        return True

    def moves_available(self) -> list[str]:
        return [d for d in self._DELTA if self.can_move(d)]

    # ------------------------------------------------------------------
    # Copy
    # ------------------------------------------------------------------

    def copy(self) -> Board:
        return Board(self.tiles)


# ----------------------------------------------------------------------
# Solvability helpers
# ----------------------------------------------------------------------

def count_inversions(tiles: list[int]) -> int:
    """Count inversions among non-blank tiles (ignore 0)."""
    non_blank = [t for t in tiles if t != 0]
    count = 0
    n = len(non_blank)
    for i in range(n):
        for j in range(i + 1, n):
            if non_blank[i] > non_blank[j]:
                count += 1
    return count


def is_solvable(tiles: list[int]) -> bool:
    """
    A 4x4 puzzle is solvable iff:
      (count_inversions + blank_row_from_bottom) % 2 == 0
    where blank_row_from_bottom uses 1-based indexing from the bottom.
    """
    blank_idx = tiles.index(0)
    blank_row_from_top = blank_idx // Board.SIZE              # 0-based from top
    blank_row_from_bottom = Board.SIZE - 1 - blank_row_from_top  # 0-based from bottom
    return (count_inversions(tiles) + blank_row_from_bottom) % 2 == 0


# ----------------------------------------------------------------------
# Shuffle
# ----------------------------------------------------------------------

def shuffle(rng: random.Random | None = None) -> list[int]:
    """
    Return a solvable random permutation of [1..15, 0].

    Strategy: shuffle randomly, then fix parity if needed by swapping
    the first two non-blank tiles (changes inversion count by ±1 without
    moving the blank, thus flipping solvability).
    """
    r = rng or random
    tiles = list(range(1, Board.TILES)) + [0]
    r.shuffle(tiles)
    if not is_solvable(tiles):
        # Swap positions 0 and 1 (both non-blank after shuffle in practice,
        # but find the first two non-blank positions to be safe).
        non_blank = [i for i, v in enumerate(tiles) if v != 0]
        i, j = non_blank[0], non_blank[1]
        tiles[i], tiles[j] = tiles[j], tiles[i]
    return tiles
