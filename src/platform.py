import pygame

from src.settings import WIDTH, PLATFORM_HEIGHT, PLATFORM_COLOR


class Platform:
    def __init__(self, y):
        self.rect = pygame.Rect(0, y, WIDTH, PLATFORM_HEIGHT)
        self.color = PLATFORM_COLOR

    def draw(self, screen, offset=(0, 0)):
        glow_surface = pygame.Surface((WIDTH, PLATFORM_HEIGHT + 24), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (80, 255, 140, 60), glow_surface.get_rect(), border_radius=8)
        screen.blit(glow_surface, (0 + offset[0], self.rect.y - 10 + offset[1]))
        pygame.draw.rect(screen, self.color, (self.rect.x + offset[0], self.rect.y + offset[1], self.rect.width, self.rect.height))
