import math
import random
import pygame

from src.settings import BALL_COLOR, BALL_RADIUS, BALL_START_SPEED, BALL_MAX_SPEED, BALL_SPEED_INCREMENT, BALL_SPEED_LEVEL_STEP
from src.utils import clamp, random_direction


class Ball:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - BALL_RADIUS, y - BALL_RADIUS, BALL_RADIUS * 2, BALL_RADIUS * 2)
        self.velocity = [0, 0]
        self.speed = BALL_START_SPEED
        self.color = BALL_COLOR
        self.trail = []
        self.hit_streak = 0

    def reset(self):
        self.rect.center = (500, 350)
        self.velocity = random_direction(BALL_START_SPEED)
        self.speed = BALL_START_SPEED
        self.hit_streak = 0
        self.trail.clear()

    def launch(self):
        self.velocity = random_direction(self.speed)

    def update(self, dt):
        self.rect.x += self.velocity[0] * dt
        self.rect.y += self.velocity[1] * dt
        self.trail.append((self.rect.centerx, self.rect.centery))
        if len(self.trail) > 18:
            self.trail.pop(0)

    def bounce_off_paddle(self, paddle):
        self.velocity[0] *= -1
        self.velocity[0] = clamp(self.velocity[0], -BALL_MAX_SPEED, BALL_MAX_SPEED)
        self.velocity[1] += random.uniform(-70, 70)
        self.speed = min(BALL_MAX_SPEED, self.speed + BALL_SPEED_INCREMENT)
        self.hit_streak += 1
        if self.hit_streak % BALL_SPEED_LEVEL_STEP == 0:
            self.speed = min(BALL_MAX_SPEED, self.speed + 40)
        self.rect.x = paddle.rect.x + paddle.rect.width + 4 if self.velocity[0] > 0 else paddle.rect.x - self.rect.width - 4

    def bounce_off_wall(self):
        self.velocity[1] *= -1

    def bounce_off_platform(self):
        self.velocity[1] = abs(self.velocity[1]) * -1
        self.rect.y = 700 - 18 - self.rect.height

    def draw(self, screen, offset=(0, 0)):
        for index, (x, y) in enumerate(self.trail[-10:]):
            alpha = max(20, 255 * (index + 1) / 10)
            trail_surface = pygame.Surface((6, 6), pygame.SRCALPHA)
            pygame.draw.circle(trail_surface, (255, 255, 255, alpha), (3, 3), 3)
            screen.blit(trail_surface, (x - 3 + offset[0], y - 3 + offset[1]))

        glow_surface = pygame.Surface((BALL_RADIUS * 2 + 18, BALL_RADIUS * 2 + 18), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (255, 255, 255, 70), (BALL_RADIUS + 9, BALL_RADIUS + 9), BALL_RADIUS + 6)
        screen.blit(glow_surface, (self.rect.x - 9 + offset[0], self.rect.y - 9 + offset[1]))
        pygame.draw.circle(screen, self.color, (self.rect.centerx + offset[0], self.rect.centery + offset[1]), BALL_RADIUS)
