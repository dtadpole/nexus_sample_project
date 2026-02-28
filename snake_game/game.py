"""Snake game data model and logic."""

from __future__ import annotations

import random
from collections import deque
from enum import Enum
from typing import NamedTuple


class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)


# Pairs of directions that are opposites — pressing one while moving the other is ignored.
_OPPOSITES: set[frozenset[Direction]] = {
    frozenset({Direction.UP, Direction.DOWN}),
    frozenset({Direction.LEFT, Direction.RIGHT}),
}


class Point(NamedTuple):
    y: int
    x: int


class SnakeGame:
    """Core snake game state and logic.

    The board is *height* rows by *width* columns.
    Rows 0 and height-1, and columns 0 and width-1, are walls.
    The playable area is the interior rectangle.
    """

    def __init__(self, height: int = 20, width: int = 40) -> None:
        self.height = height
        self.width = width
        self.reset()

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def reset(self) -> None:
        """Reset the game to the initial state."""
        mid_y = self.height // 2
        mid_x = self.width // 2
        self.snake: deque[Point] = deque(
            [Point(mid_y, mid_x - 2), Point(mid_y, mid_x - 1), Point(mid_y, mid_x)]
        )
        self.direction = Direction.RIGHT
        self._pending_direction: Direction | None = None
        self.score = 0
        self.game_over = False
        self.win = False
        self.place_food()

    def place_food(self) -> None:
        """Place food on a random empty cell inside the walls."""
        snake_set = set(self.snake)
        empty: list[Point] = []
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                p = Point(y, x)
                if p not in snake_set:
                    empty.append(p)
        if not empty:
            # Board is full — the snake wins.
            self.win = True
            self.game_over = True
            self.food: Point | None = None
            return
        self.food = random.choice(empty)

    def change_direction(self, new_dir: Direction) -> None:
        """Buffer a direction change for the next tick.

        Reverse directions are silently ignored, and only one change is
        accepted per tick to prevent rapid-key exploits.
        """
        if self._pending_direction is not None:
            return  # already buffered one change this tick
        if frozenset({self.direction, new_dir}) in _OPPOSITES:
            return
        self._pending_direction = new_dir

    def tick(self) -> None:
        """Advance the game by one frame.

        Moves the snake head, checks collisions, eats food or trims
        the tail.
        """
        if self.game_over:
            return

        # Apply buffered direction change.
        if self._pending_direction is not None:
            self.direction = self._pending_direction
            self._pending_direction = None

        dy, dx = self.direction.value
        head = self.snake[-1]
        new_head = Point(head.y + dy, head.x + dx)

        # Wall collision.
        if (
            new_head.y <= 0
            or new_head.y >= self.height - 1
            or new_head.x <= 0
            or new_head.x >= self.width - 1
        ):
            self.game_over = True
            return

        # Self collision.
        if new_head in self.snake:
            self.game_over = True
            return

        self.snake.append(new_head)

        if new_head == self.food:
            self.score += 1
            self.place_food()  # may set win/game_over
        else:
            self.snake.popleft()

    @property
    def tick_ms(self) -> int:
        """Return the tick interval in milliseconds (progressive speed)."""
        base = 200
        # Every 5 points, decrease interval by 8ms, down to a floor of 90ms.
        return max(90, base - (self.score // 5) * 8)
