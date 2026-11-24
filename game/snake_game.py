
import random
import numpy as np
import pygame

# ==========================================
# GAME CONFIGURATION
# ==========================================

BLOCK_SIZE = 20
GRID_WIDTH = 20
GRID_HEIGHT = 20

WINDOW_WIDTH = GRID_WIDTH * BLOCK_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * BLOCK_SIZE

BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)


# ==========================================
# SNAKE GAME ENVIRONMENT
# ==========================================

class SnakeGameAI:

    def __init__(self):
        self.reset()

    # ======================================
    # RESET GAME
    # ======================================

    def reset(self):
        self.direction = "RIGHT"

        self.head = (
            GRID_WIDTH // 2,
            GRID_HEIGHT // 2
        )

        self.snake = [
            self.head,
            (self.head[0] - 1, self.head[1]),
            (self.head[0] - 2, self.head[1])
        ]

        self.score = 0
        self.frame_iteration = 0
        self.game_over = False

        self._place_food()

        return self.get_state()

    # ======================================
    # PLACE FOOD
    # ======================================

    def _place_food(self):

        while True:

            self.food = (
                random.randint(0, GRID_WIDTH - 1),
                random.randint(0, GRID_HEIGHT - 1)
            )

            if self.food not in self.snake:
                break

    # ======================================
    # AI MOVEMENT
    # ======================================

    def _normalize_action(self, action):
        """Accept either an integer action (0/1/2) or a one-hot list."""
        if isinstance(action, (int, np.integer)):
            index = int(action)
            one_hot = [0, 0, 0]
            if 0 <= index < 3:
                one_hot[index] = 1
            return one_hot
        return [int(x) for x in action]

    def _move(self, action):

        action = self._normalize_action(action)

        directions = ["RIGHT", "DOWN", "LEFT", "UP"]

        current_index = directions.index(self.direction)

        if action == [1, 0, 0]:
            new_direction = current_index

        elif action == [0, 1, 0]:
            new_direction = (current_index + 1) % 4

        else:
            new_direction = (current_index - 1) % 4

        self.direction = directions[new_direction]

        x, y = self.head

        if self.direction == "RIGHT":
            x += 1

        elif self.direction == "LEFT":
            x -= 1

        elif self.direction == "UP":
            y -= 1

        elif self.direction == "DOWN":
            y += 1

        self.head = (x, y)

    # ======================================
    # PLAYER MOVEMENT
    # ======================================

    def step_player(self, direction):

        directions = ["RIGHT", "DOWN", "LEFT", "UP"]

        if self.game_over:
            return self.get_state(), 0, True, self.score

        if direction not in directions:
            direction = self.direction

        current_index = directions.index(self.direction)
        new_index = directions.index(direction)

        # Prevent direct reversal
        if (new_index - current_index) % 4 == 2:
            direction = self.direction

        self.direction = direction

        # Continue straight using the existing game logic
        return self.step([1, 0, 0])

    # ======================================
    # COLLISION DETECTION
    # ======================================

    def _is_collision(self):

        x, y = self.head

        if x < 0 or x >= GRID_WIDTH:
            return True

        if y < 0 or y >= GRID_HEIGHT:
            return True

        if self.head in self.snake[1:-1]:
            return True

        return False

    # ======================================
    # GET DQN STATE
    # ======================================

    def get_state(self):

        directions = ["RIGHT", "DOWN", "LEFT", "UP"]

        current = directions.index(self.direction)

        def danger(direction_index):

            direction = directions[direction_index % 4]

            x, y = self.head

            if direction == "RIGHT":
                x += 1

            elif direction == "LEFT":
                x -= 1

            elif direction == "UP":
                y -= 1

            elif direction == "DOWN":
                y += 1

            point = (x, y)

            return (
                x < 0 or x >= GRID_WIDTH or
                y < 0 or y >= GRID_HEIGHT or
                point in self.snake[:-1]
            )

        return np.array([

            danger(current),
            danger(current + 1),
            danger(current - 1),

            self.direction == "LEFT",
            self.direction == "RIGHT",
            self.direction == "UP",
            self.direction == "DOWN",

            self.food[0] < self.head[0],
            self.food[0] > self.head[0],
            self.food[1] < self.head[1],
            self.food[1] > self.head[1]

        ], dtype=int)

    # ======================================
    # GAME STEP - AI AND PLAYER
    # ======================================

    def step(self, action):

        if self.game_over:
            return self.get_state(), 0, True, self.score

        self.frame_iteration += 1

        self._move(action)

        reward = -0.1
        done = False

        if self._is_collision():

            self.game_over = True

            return self.get_state(), -10, True, self.score

        self.snake.insert(0, self.head)

        if self.head == self.food:

            self.score += 1

            reward = 10

            self._place_food()

        else:

            self.snake.pop()

        if self.frame_iteration > 100 * len(self.snake):

            done = True
            reward = -10
            self.game_over = True

        return self.get_state(), reward, done, self.score

    # ======================================
    # RENDER GAME
    # ======================================

    def render(self):

        surface = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        surface.fill(BLACK)

        # Draw faint grid overlay
        for gx in range(0, WINDOW_WIDTH, BLOCK_SIZE):
            pygame.draw.line(surface, (15, 35, 15), (gx, 0), (gx, WINDOW_HEIGHT))
        for gy in range(0, WINDOW_HEIGHT, BLOCK_SIZE):
            pygame.draw.line(surface, (15, 35, 15), (0, gy), (WINDOW_WIDTH, gy))

        # Draw snake
        for index, (x, y) in enumerate(self.snake):

            color = GREEN

            pygame.draw.rect(
                surface,
                color,
                (
                    x * BLOCK_SIZE,
                    y * BLOCK_SIZE,
                    BLOCK_SIZE,
                    BLOCK_SIZE
                )
            )

        # Draw food
        pygame.draw.rect(
            surface,
            RED,
            (
                self.food[0] * BLOCK_SIZE,
                self.food[1] * BLOCK_SIZE,
                BLOCK_SIZE,
                BLOCK_SIZE
            )
        )

        image = pygame.surfarray.array3d(surface)

        return np.transpose(image, (1, 0, 2))
