"""Curses-based renderer for the snake game."""

from __future__ import annotations

import curses
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from snake_game.game import SnakeGame

# Color pair IDs.
_COLOR_WALL = 1
_COLOR_FOOD = 2
_COLOR_SNAKE = 3
_COLOR_HEAD = 4
_COLOR_GAMEOVER = 5
_COLOR_SCORE = 6

_colors_initialized = False


def init_colors() -> None:
    """Initialize curses color pairs. Safe to call multiple times."""
    global _colors_initialized
    if _colors_initialized:
        return
    try:
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(_COLOR_WALL, curses.COLOR_WHITE, -1)
        curses.init_pair(_COLOR_FOOD, curses.COLOR_RED, -1)
        curses.init_pair(_COLOR_SNAKE, curses.COLOR_GREEN, -1)
        curses.init_pair(_COLOR_HEAD, curses.COLOR_GREEN, -1)
        curses.init_pair(_COLOR_GAMEOVER, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(_COLOR_SCORE, curses.COLOR_CYAN, -1)
        _colors_initialized = True
    except curses.error:
        pass  # Terminal doesn't support colors; fall back to no color.


def render(stdscr: curses.window, game: SnakeGame) -> None:
    """Draw the current game state onto *stdscr*."""
    stdscr.erase()
    max_y, max_x = stdscr.getmaxyx()

    # Guard: terminal too small.
    if max_y < game.height + 1 or max_x < game.width:
        msg = f"Terminal too small! Need at least {game.height + 1} rows x {game.width} cols."
        try:
            stdscr.addstr(0, 0, msg[: max_x - 1])
        except curses.error:
            pass
        stdscr.refresh()
        return

    wall_attr = curses.color_pair(_COLOR_WALL) | curses.A_BOLD if _colors_initialized else 0
    food_attr = curses.color_pair(_COLOR_FOOD) | curses.A_BOLD if _colors_initialized else curses.A_BOLD
    snake_attr = curses.color_pair(_COLOR_SNAKE) if _colors_initialized else 0
    head_attr = curses.color_pair(_COLOR_HEAD) | curses.A_BOLD if _colors_initialized else curses.A_BOLD
    score_attr = curses.color_pair(_COLOR_SCORE) if _colors_initialized else 0

    # Draw border.
    for x in range(game.width):
        _safe_addch(stdscr, 0, x, "#", wall_attr)
        _safe_addch(stdscr, game.height - 1, x, "#", wall_attr)
    for y in range(game.height):
        _safe_addch(stdscr, y, 0, "#", wall_attr)
        _safe_addch(stdscr, y, game.width - 1, "#", wall_attr)

    # Draw food.
    if game.food is not None:
        _safe_addstr(stdscr, game.food.y, game.food.x, "*", food_attr)

    # Draw snake body.
    for segment in game.snake:
        _safe_addstr(stdscr, segment.y, segment.x, "O", snake_attr)

    # Draw head distinctly.
    head = game.snake[-1]
    _safe_addstr(stdscr, head.y, head.x, "@", head_attr)

    # Score line below the board.
    score_line = f" Score: {game.score}  |  Speed: {game.tick_ms}ms "
    _safe_addstr(stdscr, game.height, 0, score_line, score_attr)

    stdscr.refresh()


def render_game_over(stdscr: curses.window, game: SnakeGame) -> None:
    """Overlay a game-over message on the board."""
    render(stdscr, game)
    mid_y = game.height // 2
    mid_x = game.width // 2

    if game.win:
        msg = " YOU WIN! "
    else:
        msg = " GAME OVER "
    score_msg = f" Score: {game.score} "
    prompt = " [R]estart  [Q]uit "

    gameover_attr = curses.color_pair(_COLOR_GAMEOVER) | curses.A_REVERSE if _colors_initialized else curses.A_REVERSE

    for i, line in enumerate((msg, score_msg, prompt)):
        x = max(0, mid_x - len(line) // 2)
        _safe_addstr(stdscr, mid_y - 1 + i, x, line, gameover_attr)

    stdscr.refresh()


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _safe_addstr(
    stdscr: curses.window, y: int, x: int, s: str, attr: int = 0
) -> None:
    try:
        stdscr.addstr(y, x, s, attr)
    except curses.error:
        pass


def _safe_addch(
    stdscr: curses.window, y: int, x: int, ch: str, attr: int = 0
) -> None:
    try:
        stdscr.addch(y, x, ch, attr)
    except curses.error:
        pass
