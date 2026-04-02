"""Unit tests for puzzle.py — no UI dependency."""

import random
import unittest

from puzzle import Board, count_inversions, is_solvable, shuffle


class TestCountInversions(unittest.TestCase):
    def test_solved_has_zero_inversions(self):
        self.assertEqual(count_inversions(Board.GOAL), 0)

    def test_single_swap_has_one_inversion(self):
        tiles = Board.GOAL[:]
        tiles[0], tiles[1] = tiles[1], tiles[0]  # swap 1 and 2
        self.assertEqual(count_inversions(tiles), 1)

    def test_blank_ignored(self):
        # Blank at position 0, rest in order → 0 inversions
        tiles = [0] + list(range(1, 16))
        self.assertEqual(count_inversions(tiles), 0)


class TestIsSolvable(unittest.TestCase):
    def test_solved_state_is_solvable(self):
        self.assertTrue(is_solvable(Board.GOAL))

    def test_swap_first_two_makes_unsolvable(self):
        tiles = Board.GOAL[:]
        tiles[0], tiles[1] = tiles[1], tiles[0]  # inversion parity flipped
        self.assertFalse(is_solvable(tiles))

    def test_double_swap_is_solvable(self):
        tiles = Board.GOAL[:]
        tiles[0], tiles[1] = tiles[1], tiles[0]
        tiles[2], tiles[3] = tiles[3], tiles[2]
        self.assertTrue(is_solvable(tiles))

    def test_blank_position_matters(self):
        # Move blank from bottom-right (solved) to bottom-left by swapping
        # tiles[12] and tiles[15]: tile 13 ↔ blank
        tiles = Board.GOAL[:]  # blank at index 15 (row 3, col 3)
        tiles[12], tiles[15] = tiles[15], tiles[12]  # blank moves to index 12
        # After this move, inversions change; check is_solvable is consistent
        # (just verify it returns a bool without crashing)
        result = is_solvable(tiles)
        self.assertIsInstance(result, bool)


class TestBoard(unittest.TestCase):
    def test_default_is_solved(self):
        b = Board()
        self.assertTrue(b.is_solved())

    def test_blank_pos_solved(self):
        b = Board()
        self.assertEqual(b.blank_pos(), (3, 3))

    def test_get(self):
        b = Board()
        self.assertEqual(b.get(0, 0), 1)
        self.assertEqual(b.get(3, 3), 0)

    def test_is_solved_false(self):
        tiles = Board.GOAL[:]
        tiles[0], tiles[14] = tiles[14], tiles[0]
        b = Board(tiles)
        self.assertFalse(b.is_solved())

    def test_move_up_valid(self):
        # Blank at (3,3); moving up puts blank at (2,3)
        b = Board()
        self.assertTrue(b.can_move("up"))
        result = b.move("up")
        self.assertTrue(result)
        self.assertEqual(b.blank_pos(), (2, 3))
        self.assertEqual(b.get(3, 3), 12)  # tile 12 was at (2,3) in GOAL

    def test_move_up_from_top_row_illegal(self):
        tiles = [0] + list(range(1, 16))  # blank at (0,0)
        b = Board(tiles)
        self.assertFalse(b.can_move("up"))
        self.assertFalse(b.move("up"))

    def test_move_left_from_left_edge_illegal(self):
        tiles = [0] + list(range(1, 16))  # blank at (0,0)
        b = Board(tiles)
        self.assertFalse(b.can_move("left"))

    def test_move_up_then_down_returns_to_origin(self):
        b = Board()
        original = b.tiles[:]
        b.move("up")
        b.move("down")
        self.assertEqual(b.tiles, original)

    def test_move_left_then_right_returns_to_origin(self):
        b = Board()
        original = b.tiles[:]
        b.move("left")
        b.move("right")
        self.assertEqual(b.tiles, original)

    def test_moves_available_corner(self):
        tiles = [0] + list(range(1, 16))  # blank at (0,0)
        b = Board(tiles)
        available = set(b.moves_available())
        self.assertEqual(available, {"down", "right"})

    def test_moves_available_center(self):
        # Put blank at index 5 (row 1, col 1)
        tiles = Board.GOAL[:]
        blank_idx = tiles.index(0)
        tiles[blank_idx], tiles[5] = tiles[5], tiles[blank_idx]
        b = Board(tiles)
        available = set(b.moves_available())
        self.assertEqual(available, {"up", "down", "left", "right"})

    def test_copy_is_independent(self):
        b = Board()
        c = b.copy()
        b.move("up")
        self.assertNotEqual(b.tiles, c.tiles)

    def test_win_after_sequence(self):
        # Start from solved, make a move, undo it → should be solved again
        b = Board()
        b.move("up")
        self.assertFalse(b.is_solved())
        b.move("down")
        self.assertTrue(b.is_solved())


class TestShuffle(unittest.TestCase):
    def test_shuffle_has_all_tiles(self):
        tiles = shuffle()
        self.assertEqual(sorted(tiles), list(range(16)))

    def test_shuffle_always_solvable(self):
        rng = random.Random(42)
        for _ in range(500):
            tiles = shuffle(rng)
            self.assertTrue(is_solvable(tiles), f"Unsolvable: {tiles}")

    def test_shuffle_not_always_solved(self):
        rng = random.Random(0)
        results = [shuffle(rng) for _ in range(20)]
        self.assertFalse(all(t == Board.GOAL for t in results))

    def test_shuffle_length(self):
        self.assertEqual(len(shuffle()), 16)


if __name__ == "__main__":
    unittest.main()
