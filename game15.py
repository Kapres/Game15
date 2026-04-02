"""
game15.py — terminal UI and game loop for the 15-puzzle.

Controls:
  W / ↑ / K   — move blank up
  S / ↓ / J   — move blank down
  A / ← / H   — move blank left
  D / → / L   — move blank right
  R           — restart
  Q / Ctrl-C  — quit
"""

from __future__ import annotations

import os
import sys

from puzzle import Board, shuffle

# Detect platform for keyboard input and screen clear
_WINDOWS = sys.platform == "win32"


# ----------------------------------------------------------------------
# Keyboard input
# ----------------------------------------------------------------------

if _WINDOWS:
    import msvcrt

    def read_key() -> bytes:
        """Read a keypress on Windows using msvcrt."""
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            # Special key: arrow keys, function keys, etc.
            ch2 = msvcrt.getwch()
            special = {
                "H": b"\x1b[A",  # Arrow Up
                "P": b"\x1b[B",  # Arrow Down
                "M": b"\x1b[C",  # Arrow Right
                "K": b"\x1b[D",  # Arrow Left
            }
            return special.get(ch2, b"")
        return ch.encode("utf-8", errors="replace")

else:
    import tty
    import termios

    def read_key() -> bytes:
        """Read a single keypress (or escape sequence) from stdin in raw mode."""
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.buffer.read(1)
            if ch == b"\x1b":
                ch2 = sys.stdin.buffer.read(1)
                if ch2 == b"[":
                    ch3 = sys.stdin.buffer.read(1)
                    return b"\x1b[" + ch3
                return ch
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


def parse_input(key: bytes) -> str | None:
    """Map raw key bytes to a game action string or None."""
    mapping: dict[bytes, str] = {
        b"w": "up",    b"W": "up",
        b"s": "down",  b"S": "down",
        b"a": "left",  b"A": "left",
        b"d": "right", b"D": "right",
        # vim keys
        b"k": "up",    b"K": "up",
        b"j": "down",  b"J": "down",
        b"h": "left",  b"H": "left",
        b"l": "right", b"L": "right",
        # arrow keys (both platforms use same escape sequences internally)
        b"\x1b[A": "up",
        b"\x1b[B": "down",
        b"\x1b[C": "right",
        b"\x1b[D": "left",
        # meta
        b"r": "restart", b"R": "restart",
        b"q": "quit",    b"Q": "quit",
        b"\x03": "quit",  # Ctrl-C
    }
    return mapping.get(key)


# ----------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------

_SEP = "+----+----+----+----+"


def _fmt_cell(val: int) -> str:
    return "    " if val == 0 else f" {val:2d} "


def render_board(board: Board, moves: int) -> str:
    lines = [f"  15-Puzzle   Moves: {moves}", "", _SEP]
    for row in range(Board.SIZE):
        cells = [_fmt_cell(board.get(row, col)) for col in range(Board.SIZE)]
        lines.append("|" + "|".join(cells) + "|")
        lines.append(_SEP)
    lines += [
        "",
        "  [W/S/A/D] or arrows  [R] restart  [Q] quit",
    ]
    return "\n".join(lines)


def render_win(moves: int) -> str:
    lines = [
        _SEP,
        "|  1 |  2 |  3 |  4 |",
        _SEP,
        "|  5 |  6 |  7 |  8 |",
        _SEP,
        "|  9 | 10 | 11 | 12 |",
        _SEP,
        "| 13 | 14 | 15 |    |",
        _SEP,
        "",
        f"  Congratulations! Solved in {moves} moves.",
        "",
        "  [R] play again   [Q] quit",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------
# Game loop
# ----------------------------------------------------------------------

def _clear() -> None:
    if _WINDOWS:
        os.system("cls")
    else:
        sys.stdout.write("\x1b[H\x1b[J")
        sys.stdout.flush()


def run_game() -> None:
    board = Board(shuffle())
    moves = 0

    while True:
        _clear()

        if board.is_solved():
            print(render_win(moves))
            while True:
                key = read_key()
                action = parse_input(key)
                if action == "restart":
                    board = Board(shuffle())
                    moves = 0
                    break
                if action == "quit":
                    return
        else:
            print(render_board(board, moves))
            key = read_key()
            action = parse_input(key)

            if action == "quit":
                return
            if action == "restart":
                board = Board(shuffle())
                moves = 0
            elif action in ("up", "down", "left", "right"):
                if board.move(action):
                    moves += 1


def main() -> None:
    try:
        run_game()
    except KeyboardInterrupt:
        pass
    finally:
        _clear()
        print("Goodbye!")


if __name__ == "__main__":
    main()
