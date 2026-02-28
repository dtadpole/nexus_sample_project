"""Entry point for the snake game."""

from __future__ import annotations

import curses
import sys

from snake_game.game import Direction, SnakeGame
from snake_game.renderer import init_colors, render, render_game_over

# Map curses key constants to Direction.
_KEY_MAP: dict[int, Direction] = {
    curses.KEY_UP: Direction.UP,
    curses.KEY_DOWN: Direction.DOWN,
    curses.KEY_LEFT: Direction.LEFT,
    curses.KEY_RIGHT: Direction.RIGHT,
}

# Minimum playable board size (walls + at least 3x3 interior).
_MIN_HEIGHT = 5
_MIN_WIDTH = 7


def _board_size_from_terminal(stdscr: curses.window) -> tuple[int, int]:
    """Compute board height and width from current terminal dimensions."""
    max_y, max_x = stdscr.getmaxyx()
    # Reserve 1 row for the score line below the board.
    height = max(min(max_y - 1, 40), _MIN_HEIGHT)
    width = max(min(max_x, 80), _MIN_WIDTH)
    return height, width


def _run(stdscr: curses.window) -> None:
    curses.curs_set(0)  # hide cursor
    stdscr.nodelay(False)
    init_colors()

    height, width = _board_size_from_terminal(stdscr)
    game = SnakeGame(height=height, width=width)

    while True:
        # Set timeout for this tick (progressive speed).
        stdscr.timeout(game.tick_ms)

        render(stdscr, game)
        key = stdscr.getch()

        if key == ord("q"):
            return

        if game.game_over:
            render_game_over(stdscr, game)
            # Wait for restart or quit (blocking).
            stdscr.timeout(-1)
            while True:
                k = stdscr.getch()
                if k == ord("r"):
                    game.reset()
                    break
                if k == ord("q"):
                    return
            continue

        direction = _KEY_MAP.get(key)
        if direction is not None:
            game.change_direction(direction)

        game.tick()


def main() -> None:
    try:
        curses.wrapper(_run)
    except KeyboardInterrupt:
        pass
    finally:
        print("Thanks for playing!")
        sys.exit(0)


if __name__ == "__main__":
    main()
