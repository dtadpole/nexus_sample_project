"""Unit tests for the SnakeGame model."""

from __future__ import annotations

import unittest
from collections import deque

from snake_game.game import Direction, Point, SnakeGame


class TestSnakeGameInit(unittest.TestCase):
    def test_initial_state(self) -> None:
        game = SnakeGame(height=20, width=40)
        self.assertEqual(len(game.snake), 3)
        self.assertFalse(game.game_over)
        self.assertFalse(game.win)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.direction, Direction.RIGHT)
        self.assertIsNotNone(game.food)

    def test_food_not_on_snake(self) -> None:
        game = SnakeGame()
        snake_set = set(game.snake)
        self.assertNotIn(game.food, snake_set)


class TestMovement(unittest.TestCase):
    def test_move_right(self) -> None:
        game = SnakeGame()
        head_before = game.snake[-1]
        game.tick()
        head_after = game.snake[-1]
        self.assertEqual(head_after.x, head_before.x + 1)
        self.assertEqual(head_after.y, head_before.y)

    def test_move_up(self) -> None:
        game = SnakeGame()
        game.change_direction(Direction.UP)
        head_before = game.snake[-1]
        game.tick()
        head_after = game.snake[-1]
        self.assertEqual(head_after.y, head_before.y - 1)
        self.assertEqual(head_after.x, head_before.x)

    def test_move_down(self) -> None:
        game = SnakeGame()
        game.change_direction(Direction.DOWN)
        head_before = game.snake[-1]
        game.tick()
        head_after = game.snake[-1]
        self.assertEqual(head_after.y, head_before.y + 1)

    def test_move_left(self) -> None:
        game = SnakeGame()
        # Can't go LEFT while going RIGHT, so go UP first, then LEFT.
        game.change_direction(Direction.UP)
        game.tick()
        game.change_direction(Direction.LEFT)
        head_before = game.snake[-1]
        game.tick()
        head_after = game.snake[-1]
        self.assertEqual(head_after.x, head_before.x - 1)

    def test_snake_length_stays_same_without_food(self) -> None:
        game = SnakeGame()
        # Move food far away so we don't accidentally eat it.
        game.food = Point(1, 1)
        length_before = len(game.snake)
        game.tick()
        self.assertEqual(len(game.snake), length_before)


class TestFoodAndGrowth(unittest.TestCase):
    def test_eating_food_increases_score(self) -> None:
        game = SnakeGame()
        head = game.snake[-1]
        # Place food directly in front of the snake.
        game.food = Point(head.y, head.x + 1)
        game.tick()
        self.assertEqual(game.score, 1)

    def test_eating_food_grows_snake(self) -> None:
        game = SnakeGame()
        head = game.snake[-1]
        game.food = Point(head.y, head.x + 1)
        length_before = len(game.snake)
        game.tick()
        self.assertEqual(len(game.snake), length_before + 1)


class TestCollisions(unittest.TestCase):
    def test_wall_collision_right(self) -> None:
        game = SnakeGame(height=20, width=40)
        # Place snake head one step from the right wall.
        game.snake = deque([Point(10, 36), Point(10, 37), Point(10, 38)])
        game.direction = Direction.RIGHT
        game.food = Point(1, 1)
        game.tick()
        self.assertTrue(game.game_over)

    def test_wall_collision_top(self) -> None:
        game = SnakeGame(height=20, width=40)
        game.snake = deque([Point(3, 10), Point(2, 10), Point(1, 10)])
        game.direction = Direction.UP
        game.food = Point(15, 15)
        game.tick()
        self.assertTrue(game.game_over)

    def test_self_collision(self) -> None:
        game = SnakeGame(height=20, width=40)
        # Arrange a snake that will collide with itself.
        game.snake = deque([
            Point(5, 5),
            Point(5, 6),
            Point(5, 7),
            Point(4, 7),
            Point(4, 6),
        ])
        game.direction = Direction.DOWN
        game.food = Point(15, 15)
        game.tick()
        # Head moves to (5, 6) which is already in the body.
        self.assertTrue(game.game_over)


class TestDirectionChanges(unittest.TestCase):
    def test_reverse_direction_ignored(self) -> None:
        game = SnakeGame()
        self.assertEqual(game.direction, Direction.RIGHT)
        game.change_direction(Direction.LEFT)
        game.tick()
        # Direction should still be RIGHT.
        self.assertEqual(game.direction, Direction.RIGHT)

    def test_reverse_up_down_ignored(self) -> None:
        game = SnakeGame()
        game.change_direction(Direction.UP)
        game.tick()
        self.assertEqual(game.direction, Direction.UP)
        game.change_direction(Direction.DOWN)
        game.tick()
        self.assertEqual(game.direction, Direction.UP)

    def test_only_one_direction_per_tick(self) -> None:
        game = SnakeGame()
        game.change_direction(Direction.UP)
        game.change_direction(Direction.LEFT)  # should be ignored (already buffered)
        game.tick()
        self.assertEqual(game.direction, Direction.UP)


class TestProgressiveSpeed(unittest.TestCase):
    def test_speed_increases_with_score(self) -> None:
        game = SnakeGame()
        initial = game.tick_ms
        game.score = 10
        faster = game.tick_ms
        self.assertLess(faster, initial)

    def test_speed_floor(self) -> None:
        game = SnakeGame()
        game.score = 1000
        self.assertGreaterEqual(game.tick_ms, 90)


class TestTickWhenGameOver(unittest.TestCase):
    def test_tick_noop_when_game_over(self) -> None:
        game = SnakeGame()
        game.game_over = True
        snake_before = list(game.snake)
        game.tick()
        self.assertEqual(list(game.snake), snake_before)


if __name__ == "__main__":
    unittest.main()
