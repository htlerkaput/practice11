import random

import pygame
from pygame.locals import *


# Directions from the lecture code.
UP = 0
DOWN = 1
LEFT = 2
RIGHT = 3

# Game constants.
CELL_SIZE = 10
PLAY_SIZE = 400
HUD_HEIGHT = 80
SCREEN_WIDTH = PLAY_SIZE
SCREEN_HEIGHT = PLAY_SIZE + HUD_HEIGHT
START_SPEED = 8
FOODS_PER_LEVEL = 4
FOOD_LIFETIME_MS = 5000

# Colors.
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 180, 0)
RED = (255, 0, 0)
ORANGE = (255, 165, 0)
YELLOW = (255, 215, 0)
HUD_COLOR = (35, 35, 35)


class Snake:
    """Snake object continued from the lecture version."""

    def __init__(self):
        self.skin = pygame.Surface((CELL_SIZE, CELL_SIZE))
        self.skin.fill(WHITE)
        self.head = pygame.Surface((CELL_SIZE, CELL_SIZE))
        self.head.fill((200, 200, 200))
        self.reset()

    def reset(self):
        """Return the snake to the starting position."""
        self.snake = [(200, 200), (210, 200), (220, 200), (230, 200), (240, 200)]
        self.direction = RIGHT

    def crawl(self):
        """Move the snake by one cell in the current direction."""
        head_x, head_y = self.snake[-1]

        if self.direction == RIGHT:
            new_head = (head_x + CELL_SIZE, head_y)
        elif self.direction == UP:
            new_head = (head_x, head_y - CELL_SIZE)
        elif self.direction == DOWN:
            new_head = (head_x, head_y + CELL_SIZE)
        else:
            new_head = (head_x - CELL_SIZE, head_y)

        self.snake.append(new_head)
        self.snake.pop(0)

    def self_collision(self):
        """Check whether the snake head touched the body."""
        return self.snake[-1] in self.snake[:-1]

    def wall_collision(self, screen_size, walls):
        """Check border collision and collisions with level walls."""
        head_x, head_y = self.snake[-1]

        leaving_area = (
            head_x >= screen_size
            or head_x < 0
            or head_y >= screen_size
            or head_y < 0
        )

        return leaving_area or self.snake[-1] in walls

    def snake_eat_apple(self, apple_pos):
        """Check whether the snake head reached the food."""
        return self.snake[-1] == apple_pos

    def snake_bigger(self):
        """Make the snake longer after eating food."""
        self.snake.insert(0, self.snake[0])


class Apple:
    """Food object with weight and disappearance timer."""

    def __init__(self):
        self.apple = pygame.Surface((CELL_SIZE, CELL_SIZE))
        self.position = (0, 0)
        self.weight = 1
        self.spawn_time = pygame.time.get_ticks()
        self.update_appearance()

    def update_appearance(self):
        """Color the food differently depending on its weight."""
        if self.weight == 1:
            self.apple.fill(RED)
        elif self.weight == 2:
            self.apple.fill(ORANGE)
        else:
            self.apple.fill(YELLOW)

    def set_random_position(self, screen_size, snake_body, walls):
        """Generate food so it never appears on a wall or on the snake."""
        free_positions = []

        for x_pos in range(0, screen_size, CELL_SIZE):
            for y_pos in range(0, screen_size, CELL_SIZE):
                point = (x_pos, y_pos)
                if point not in snake_body and point not in walls:
                    free_positions.append(point)

        if free_positions:
            self.position = random.choice(free_positions)
            self.weight = random.choice([1, 2, 5])
            self.spawn_time = pygame.time.get_ticks()
            self.update_appearance()

    def expired(self):
        """Return True when the food stayed on screen for too long."""
        return pygame.time.get_ticks() - self.spawn_time >= FOOD_LIFETIME_MS


def build_walls(level):
    """Create extra wall layouts as the player reaches new levels."""
    walls = set()

    if level >= 2:
        for y_pos in range(100, 300, CELL_SIZE):
            walls.add((200, y_pos))

    if level >= 3:
        for x_pos in range(80, 320, CELL_SIZE):
            walls.add((x_pos, 150))

    if level >= 4:
        for y_pos in range(60, 140, CELL_SIZE):
            walls.add((80, y_pos))
            walls.add((310, 260 + (y_pos - 60)))

    return walls


def draw_hud(screen, font, score, level, speed, apple):
    """Draw score, level, speed, and current food information."""
    pygame.draw.rect(screen, HUD_COLOR, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
    score_text = font.render(f"Score: {score}", True, WHITE)
    level_text = font.render(f"Level: {level}", True, YELLOW)
    speed_text = font.render(f"Speed: {speed:.1f}", True, WHITE)
    food_text = font.render(f"Food: {apple.weight}", True, WHITE)

    screen.blit(score_text, (10, 10))
    screen.blit(level_text, (130, 10))
    screen.blit(speed_text, (230, 10))
    screen.blit(food_text, (10, 32))


def draw_walls(screen, walls):
    """Draw all current level walls."""
    for wall in walls:
        wall_rect = pygame.Rect(wall[0], wall[1] + HUD_HEIGHT, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, GREEN, wall_rect)


def draw_food_timer(screen, apple):
    """Show how much time is left before the current food disappears."""
    time_left_ms = max(0, FOOD_LIFETIME_MS - (pygame.time.get_ticks() - apple.spawn_time))
    bar_width = int((time_left_ms / FOOD_LIFETIME_MS) * (SCREEN_WIDTH - 20))
    pygame.draw.rect(screen, WHITE, (10, 60, SCREEN_WIDTH - 20, 10), 1)
    pygame.draw.rect(screen, RED, (10, 60, bar_width, 10))


def draw_game_over(screen, font_big, font_small, score, level):
    """Show the result after collision and wait for restart."""
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    game_over_text = font_big.render("Game Over", True, WHITE)
    score_text = font_small.render(f"Final score: {score}   Level: {level}", True, WHITE)
    restart_text = font_small.render("Press R to restart or ESC to quit", True, WHITE)

    screen.blit(game_over_text, game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 190)))
    screen.blit(score_text, score_text.get_rect(center=(SCREEN_WIDTH // 2, 230)))
    screen.blit(restart_text, restart_text.get_rect(center=(SCREEN_WIDTH // 2, 260)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 18)
    font_big = pygame.font.SysFont("Verdana", 34)

    snake = Snake()
    apple = Apple()

    score = 0
    foods_eaten = 0
    level = 1
    speed = START_SPEED
    walls = build_walls(level)
    apple.set_random_position(PLAY_SIZE, snake.snake, walls)
    game_over = False

    while True:
        clock.tick(speed if not game_over else 12)

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                return

            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    pygame.quit()
                    return

                # Allow restarting after losing.
                if game_over and event.key == K_r:
                    snake.reset()
                    score = 0
                    foods_eaten = 0
                    level = 1
                    speed = START_SPEED
                    walls = build_walls(level)
                    apple.set_random_position(PLAY_SIZE, snake.snake, walls)
                    game_over = False

                # Prevent the snake from turning directly into itself.
                if not game_over:
                    if event.key == K_UP and snake.direction != DOWN:
                        snake.direction = UP
                    elif event.key == K_LEFT and snake.direction != RIGHT:
                        snake.direction = LEFT
                    elif event.key == K_DOWN and snake.direction != UP:
                        snake.direction = DOWN
                    elif event.key == K_RIGHT and snake.direction != LEFT:
                        snake.direction = RIGHT

        if not game_over:
            # If the food timer runs out, remove the current food and place a new one.
            if apple.expired():
                apple.set_random_position(PLAY_SIZE, snake.snake, walls)

            snake.crawl()

            # End the game if the snake leaves the playing area, hits a wall, or hits itself.
            if snake.wall_collision(PLAY_SIZE, walls) or snake.self_collision():
                game_over = True

            # Weighted foods give different scores and still make the snake longer.
            elif snake.snake_eat_apple(apple.position):
                snake.snake_bigger()
                foods_eaten += 1
                score += apple.weight * 10

                new_level = 1 + foods_eaten // FOODS_PER_LEVEL
                if new_level != level:
                    level = new_level
                    speed += 1
                    walls = build_walls(level)

                    # If a new wall overlaps the snake, end the game.
                    if snake.snake[-1] in walls or any(part in walls for part in snake.snake):
                        game_over = True

                if not game_over:
                    apple.set_random_position(PLAY_SIZE, snake.snake, walls)

        screen.fill(BLACK)
        draw_hud(screen, font, score, level, speed, apple)
        draw_food_timer(screen, apple)

        # Draw the play field under the HUD.
        pygame.draw.rect(screen, BLACK, (0, HUD_HEIGHT, PLAY_SIZE, PLAY_SIZE))
        draw_walls(screen, walls)

        for snake_pos in snake.snake[:-1]:
            screen.blit(snake.skin, (snake_pos[0], snake_pos[1] + HUD_HEIGHT))
        head_pos = snake.snake[-1]
        screen.blit(snake.head, (head_pos[0], head_pos[1] + HUD_HEIGHT))
        screen.blit(apple.apple, (apple.position[0], apple.position[1] + HUD_HEIGHT))

        if game_over:
            draw_game_over(screen, font_big, font, score, level)

        pygame.display.update()


main()
