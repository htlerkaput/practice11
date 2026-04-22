import os
import random
import sys
import time

import pygame
from pygame.locals import K_LEFT, K_RIGHT, QUIT


# Initialize pygame modules.
pygame.init()
pygame.mixer.init()

# Set up FPS.
FPS = 60
FramePerSec = pygame.time.Clock()

# Create colors used in the HUD.
RED = (255, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
SILVER = (210, 210, 210)
BRONZE = (205, 127, 50)

# Other variables used in the game.
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
BASE_SPEED = 5
SPEED = BASE_SPEED
SCORE = 0
COINS_COLLECTED = 0
MAX_COINS_ON_ROAD = 3
COIN_SPAWN_CHANCE = 2
COIN_SIZE = (32, 32)
COINS_FOR_SPEED_UP = 5
ENEMY_SPEED_BONUS = 1

# Build absolute paths so the game works no matter where it is launched from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESOURCE_DIR = os.path.join(BASE_DIR, "resources")

# Set up fonts and text.
font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)
game_over = font.render("Game Over", True, BLACK)

# Load images and sounds from the resources folder.
background = pygame.image.load(os.path.join(RESOURCE_DIR, "AnimatedStreet.png"))
background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
crash_sound = pygame.mixer.Sound(os.path.join(RESOURCE_DIR, "crash.wav"))

# Create the game window.
DISPLAYSURF = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
DISPLAYSURF.fill(WHITE)
pygame.display.set_caption("Racer")


class Enemy(pygame.sprite.Sprite):
    """Enemy car that moves down the road and increases the score when it passes."""

    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(os.path.join(RESOURCE_DIR, "Enemy.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(40, SCREEN_WIDTH - 40), 0)

    def move(self):
        global SCORE

        self.rect.move_ip(0, SPEED)

        # When the enemy leaves the screen, move it back to the top and add score.
        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.rect.top = 0
            self.rect.center = (random.randint(40, SCREEN_WIDTH - 40), 0)


class Player(pygame.sprite.Sprite):
    """Player car controlled by the left and right arrow keys."""

    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(os.path.join(RESOURCE_DIR, "Player.png")).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = (160, 520)

    def move(self):
        pressed_keys = pygame.key.get_pressed()

        if self.rect.left > 0 and pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)

        if self.rect.right < SCREEN_WIDTH and pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)


class Coin(pygame.sprite.Sprite):
    """Coin sprite with a random weight that changes how many coins it gives."""

    def __init__(self):
        super().__init__()

        # Each coin gets a random weight and a matching border color.
        self.weight = random.choice([1, 2, 5])
        self.border_color = get_coin_color(self.weight)

        self.image = pygame.image.load(os.path.join(RESOURCE_DIR, "coin.png")).convert_alpha()
        self.image = pygame.transform.smoothscale(self.image, COIN_SIZE)
        self.image = add_coin_border(self.image, self.border_color)
        self.rect = self.image.get_rect()
        self.reset_position()

    def reset_position(self):
        """Place the coin above the screen at a random road position."""
        self.rect.center = (random.randint(45, SCREEN_WIDTH - 45), random.randint(-600, -50))

    def move(self):
        """Coins move downward together with the traffic."""
        self.rect.move_ip(0, SPEED)

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


def get_coin_color(weight):
    """Return a different border color for each coin weight."""
    if weight == 1:
        return BRONZE
    if weight == 2:
        return SILVER
    return GOLD


def add_coin_border(image, border_color):
    """Draw a colored border around the coin so different weights are visible."""
    bordered_image = image.copy()
    pygame.draw.circle(
        bordered_image,
        border_color,
        (COIN_SIZE[0] // 2, COIN_SIZE[1] // 2),
        min(COIN_SIZE) // 2 - 2,
        3,
    )
    return bordered_image


# Set up sprites.
P1 = Player()
E1 = Enemy()

# Create sprite groups.
enemies = pygame.sprite.Group()
enemies.add(E1)

coins = pygame.sprite.Group()

all_sprites = pygame.sprite.Group()
all_sprites.add(P1)
all_sprites.add(E1)

# Add a user event to gradually increase speed.
INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 1000)


def spawn_coin():
    """Randomly add weighted coins while keeping the number of active coins limited."""
    if len(coins) < MAX_COINS_ON_ROAD and random.randint(1, 100) <= COIN_SPAWN_CHANCE:
        coin = Coin()
        coins.add(coin)
        all_sprites.add(coin)


def update_enemy_speed():
    """Increase enemy speed whenever the player reaches a coin milestone."""
    global SPEED

    speed_from_coins = (COINS_COLLECTED // COINS_FOR_SPEED_UP) * ENEMY_SPEED_BONUS
    SPEED = BASE_SPEED + speed_from_coins


def draw_hud():
    """Show score, collected coin total, and the current enemy speed."""
    score_text = font_small.render(f"Score: {SCORE}", True, BLACK)
    coin_text = font_small.render(f"Coins: {COINS_COLLECTED}", True, BLACK)
    speed_text = font_small.render(f"Enemy speed: {SPEED:.1f}", True, BLACK)

    DISPLAYSURF.blit(score_text, (10, 10))
    DISPLAYSURF.blit(speed_text, (10, 35))
    DISPLAYSURF.blit(coin_text, (SCREEN_WIDTH - coin_text.get_width() - 10, 10))


# Main game loop.
while True:
    # Cycle through all events happening in the game.
    for event in pygame.event.get():
        if event.type == INC_SPEED:
            BASE_SPEED += 0.2
            update_enemy_speed()
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    # Occasionally create a new coin on the road.
    spawn_coin()

    DISPLAYSURF.blit(background, (0, 0))
    draw_hud()

    # Move and redraw all sprites.
    for entity in all_sprites:
        entity.move()
        DISPLAYSURF.blit(entity.image, entity.rect)

    # Count collected weighted coins and then recalculate enemy speed.
    collected_now = pygame.sprite.spritecollide(P1, coins, True)
    if collected_now:
        for coin in collected_now:
            COINS_COLLECTED += coin.weight
        update_enemy_speed()

    # Run this block if collision occurs between the player and an enemy.
    if pygame.sprite.spritecollideany(P1, enemies):
        crash_sound.play()
        time.sleep(0.5)

        DISPLAYSURF.fill(RED)
        DISPLAYSURF.blit(game_over, (30, 250))
        pygame.display.update()

        for entity in all_sprites:
            entity.kill()

        time.sleep(2)
        pygame.quit()
        sys.exit()

    pygame.display.update()
    FramePerSec.tick(FPS)
