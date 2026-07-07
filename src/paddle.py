import pygame

from src.settings import HEIGHT, PADDLE_HEIGHT, PADDLE_MARGIN, PADDLE_SPEED, PADDLE_WIDTH, PADDLE_LEFT_COLOR, PADDLE_RIGHT_COLOR
from src.utils import clamp


class Paddle:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x, y, PADDLE_WIDTH, PADDLE_HEIGHT)
        self.color = color
        self.speed = PADDLE_SPEED
        self.flash_timer = 0.0

    def move(self, direction, dt):
        self.rect.y = clamp(self.rect.y + direction * self.speed * dt, 0, HEIGHT - self.rect.height)

    def hit_flash(self, duration=0.08):
        self.flash_timer = max(self.flash_timer, duration)

    def update(self, dt):
        self.flash_timer = max(0.0, self.flash_timer - dt)

    def draw(self, screen, offset=(0, 0)):
        glow_surface = pygame.Surface((PADDLE_WIDTH + 20, self.rect.height + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*self.color, 35), glow_surface.get_rect(), border_radius=12)
        screen.blit(glow_surface, (self.rect.x - 10 + offset[0], self.rect.y - 10 + offset[1]))

        flash_color = self.color if self.flash_timer <= 0 else (255, 255, 255)
        pygame.draw.rect(screen, flash_color, (self.rect.x + offset[0], self.rect.y + offset[1], self.rect.width, self.rect.height), border_radius=10)
