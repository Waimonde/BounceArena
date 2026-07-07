import pygame

from src.settings import WIDTH, HEIGHT, TITLE, TEXT_COLOR, ACCENT_COLOR, PADDLE_LEFT_COLOR, PADDLE_RIGHT_COLOR, PLATFORM_COLOR, BALL_COLOR


class UI:
    def __init__(self):
        self.font = None
        self.big_font = None
        self.small_font = None
        self.title_font = None
        self._load_fonts()

    def _load_fonts(self):
        try:
            self.font = pygame.font.Font(None, 28)
            self.big_font = pygame.font.Font(None, 48)
            self.small_font = pygame.font.Font(None, 22)
            self.title_font = pygame.font.Font(None, 72)
        except Exception:
            self.font = pygame.font.SysFont("arial", 28)
            self.big_font = pygame.font.SysFont("arial", 48)
            self.small_font = pygame.font.SysFont("arial", 22)
            self.title_font = pygame.font.SysFont("arial", 72)

    def draw_score(self, screen, score_left, score_right):
        text = self.font.render(f"{score_left} : {score_right}", True, TEXT_COLOR)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 24))

    def draw_countdown(self, screen, countdown):
        if countdown > 0:
            label = self.big_font.render(str(countdown), True, ACCENT_COLOR)
            screen.blit(label, (WIDTH // 2 - label.get_width() // 2, HEIGHT // 2 - 50))

    def draw_pause_overlay(self, screen):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
        title = self.title_font.render("PAUSED", True, ACCENT_COLOR)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 160))

    def draw_game_over(self, screen, winner, score):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        screen.blit(overlay, (0, 0))
        title = self.big_font.render("GAME OVER", True, (255, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 140))
        winner_text = self.font.render(f"Winner: {winner}", True, ACCENT_COLOR)
        screen.blit(winner_text, (WIDTH // 2 - winner_text.get_width() // 2, 220))
        score_text = self.font.render(f"Final Score: {score}", True, TEXT_COLOR)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 270))

    def draw_main_menu(self, screen):
        screen.fill((6, 9, 18))
        title = self.title_font.render(TITLE, True, ACCENT_COLOR)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
        subtitle = self.font.render("Local 2-Player Arcade Duel", True, TEXT_COLOR)
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 210))

    def draw_instructions(self, screen):
        screen.fill((6, 9, 18))
        title = self.big_font.render("Instructions", True, ACCENT_COLOR)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
        lines = [
            "Keep the ball inside the arena.",
            "Left Player: W / S to move",
            "Right Player: UP / DOWN to move",
            "Press ESC to pause, SPACE to restart",
            "Bounce off paddles to score and build speed.",
        ]
        for index, line in enumerate(lines):
            text = self.font.render(line, True, TEXT_COLOR)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 180 + index * 44))
