import random
import pygame

from src.ball import Ball
from src.effects import Effects
from src.paddle import Paddle
from src.platform import Platform
from src.settings import (
    WIDTH,
    HEIGHT,
    FPS,
    TITLE,
    PADDLE_LEFT_COLOR,
    PADDLE_RIGHT_COLOR,
    BACKGROUND_COLOR,
    GRID_COLOR,
    PADDLE_MARGIN,
    PLATFORM_HEIGHT,
    BALL_RADIUS,
    SCORE_SPEED_THRESHOLD,
    ACCENT_COLOR,
)
from src.ui import UI
from src.utils import clamp, load_high_score, save_high_score


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "menu"
        self.ui = UI()
        self.effects = Effects()
        self.left_paddle = Paddle(PADDLE_MARGIN, HEIGHT // 2 - 60, PADDLE_LEFT_COLOR)
        self.right_paddle = Paddle(WIDTH - PADDLE_MARGIN - 22, HEIGHT // 2 - 60, PADDLE_RIGHT_COLOR)
        self.platform = Platform(HEIGHT - PLATFORM_HEIGHT)
        self.ball = Ball(WIDTH // 2, HEIGHT // 2)
        self.score_left = 0
        self.score_right = 0
        self.high_score = load_high_score()
        self.winner = None
        self.countdown_value = 3
        self.countdown_timer = 0.0
        self.last_time = pygame.time.get_ticks() / 1000.0
        self.sound_on = True
        self.load_sounds()
        self.reset_round()

    def load_sounds(self):
        self.sounds = {}
        self.sounds["paddle"] = self.load_sound("paddle.wav")
        self.sounds["wall"] = self.load_sound("wall.wav")
        self.sounds["platform"] = self.load_sound("platform.wav")
        self.sounds["game_over"] = self.load_sound("game_over.wav")

    def load_sound(self, filename):
        try:
            return pygame.mixer.Sound("assets/sounds/" + filename)
        except Exception:
            return None

    def play_sound(self, name):
        if not self.sound_on:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()

    def reset_round(self):
        self.ball.reset()
        self.left_paddle.rect.y = HEIGHT // 2 - self.left_paddle.rect.height // 2
        self.right_paddle.rect.y = HEIGHT // 2 - self.right_paddle.rect.height // 2
        self.countdown_value = 3
        self.countdown_timer = 0.0
        self.winner = None
        self.state = "countdown"
        self.effects = Effects()

    def start_game(self):
        self.reset_round()
        self.score_left = 0
        self.score_right = 0
        self.state = "countdown"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == "playing":
                        self.state = "paused"
                    elif self.state == "paused":
                        self.state = "playing"
                elif event.key == pygame.K_SPACE:
                    if self.state == "game_over":
                        self.start_game()
                    elif self.state == "menu":
                        self.start_game()
                elif event.key == pygame.K_r and self.state == "paused":
                    self.start_game()
                elif event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_RETURN and self.state == "menu":
                    self.start_game()
                elif event.key == pygame.K_i and self.state == "menu":
                    self.state = "instructions"
                elif event.key == pygame.K_x and self.state == "menu":
                    self.running = False
                elif event.key == pygame.K_m and self.state in {"paused", "game_over", "instructions"}:
                    self.state = "menu"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.handle_mouse_click(event.pos)

    def update(self, dt):
        if self.state == "playing":
            self.update_playing(dt)
        elif self.state == "countdown":
            self.countdown_timer += dt
            if self.countdown_timer >= 1.0:
                self.countdown_value -= 1
                self.countdown_timer = 0.0
            if self.countdown_value <= 0:
                self.state = "playing"
                self.ball.launch()
        elif self.state in {"menu", "instructions", "game_over", "paused"}:
            pass
        self.effects.update(dt)
        self.left_paddle.update(dt)
        self.right_paddle.update(dt)

    def update_playing(self, dt):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.left_paddle.move(-1, dt)
        if keys[pygame.K_s]:
            self.left_paddle.move(1, dt)
        if keys[pygame.K_UP]:
            self.right_paddle.move(-1, dt)
        if keys[pygame.K_DOWN]:
            self.right_paddle.move(1, dt)

        self.ball.update(dt)

        if self.ball.rect.top <= 0:
            self.ball.rect.y = 0
            self.ball.bounce_off_wall()
            self.effects.emit_particles(self.ball.rect.centerx, self.ball.rect.centery, (255, 255, 255), amount=8)
            self.play_sound("wall")

        if self.ball.rect.bottom >= self.platform.rect.y:
            self.ball.bounce_off_platform()
            self.effects.emit_particles(self.ball.rect.centerx, self.ball.rect.centery, (80, 255, 140), amount=12)
            self.effects.flash(0.08)
            self.play_sound("platform")

        if self.ball.rect.colliderect(self.left_paddle.rect):
            self.ball.rect.x = self.left_paddle.rect.right + 2
            self.ball.bounce_off_paddle(self.left_paddle)
            self.left_paddle.hit_flash()
            self.effects.emit_particles(self.ball.rect.centerx, self.ball.rect.centery, PADDLE_LEFT_COLOR, amount=12)
            self.effects.flash(0.06)
            self.play_sound("paddle")
            self.score_left += 1
        elif self.ball.rect.colliderect(self.right_paddle.rect):
            self.ball.rect.x = self.right_paddle.rect.left - self.ball.rect.width - 2
            self.ball.bounce_off_paddle(self.right_paddle)
            self.right_paddle.hit_flash()
            self.effects.emit_particles(self.ball.rect.centerx, self.ball.rect.centery, PADDLE_RIGHT_COLOR, amount=12)
            self.effects.flash(0.06)
            self.play_sound("paddle")
            self.score_right += 1

        if self.ball.rect.left < -60:
            self.finish_game("Player 2")
        elif self.ball.rect.right > WIDTH + 60:
            self.finish_game("Player 1")

        if self.score_left + self.score_right >= 1 and (self.score_left + self.score_right) % SCORE_SPEED_THRESHOLD == 0:
            self.ball.speed = min(920, self.ball.speed + 24)
            self.effects.shake(0.1)

    def finish_game(self, winner):
        self.state = "game_over"
        self.winner = winner
        self.play_sound("game_over")
        self.high_score = max(self.high_score, self.score_left if winner == "Player 1" else self.score_right)
        save_high_score(self.high_score)

    def draw_background(self):
        self.screen.fill(BACKGROUND_COLOR)
        for x in range(0, WIDTH, 40):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 40):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WIDTH, y), 1)

        center_line = pygame.Rect(WIDTH // 2 - 1, 0, 2, HEIGHT)
        pygame.draw.rect(self.screen, (30, 46, 66), center_line)

    def draw(self):
        offset = self.effects.screen_offset()
        self.draw_background()
        if self.state == "menu":
            self.ui.draw_main_menu(self.screen)
            self.draw_menu_buttons()
        elif self.state == "instructions":
            self.ui.draw_instructions(self.screen)
        elif self.state == "paused":
            self.ui.draw_pause_overlay(self.screen)
            self.draw_scene()
            self.draw_pause_buttons()
        else:
            self.draw_scene()
            if self.state == "game_over":
                self.ui.draw_game_over(self.screen, self.current_winner(), self.score_left + self.score_right)
                self.draw_game_over_buttons()
            elif self.state == "countdown":
                self.ui.draw_countdown(self.screen, self.countdown_value)

        self.ui.draw_score(self.screen, self.score_left, self.score_right)
        self.effects.draw(self.screen, offset)
        pygame.display.flip()

    def draw_scene(self):
        self.platform.draw(self.screen)
        self.left_paddle.draw(self.screen)
        self.right_paddle.draw(self.screen)
        self.ball.draw(self.screen)

    def draw_menu_buttons(self):
        button_y = 320
        font = self.ui.font
        for label, color in [("Start Game", PADDLE_LEFT_COLOR), ("Instructions", ACCENT_COLOR), ("Exit", PADDLE_RIGHT_COLOR)]:
            rect = pygame.Rect(WIDTH // 2 - 120, button_y, 240, 48)
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            text = font.render(label, True, (255, 255, 255))
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, button_y + 12))
            button_y += 70

    def draw_pause_buttons(self):
        font = self.ui.font
        buttons = [
            ("Resume", PADDLE_LEFT_COLOR, pygame.Rect(WIDTH // 2 - 120, 320, 240, 48)),
            ("Restart", ACCENT_COLOR, pygame.Rect(WIDTH // 2 - 120, 400, 240, 48)),
            ("Main Menu", PADDLE_RIGHT_COLOR, pygame.Rect(WIDTH // 2 - 120, 480, 240, 48)),
        ]
        for label, color, rect in buttons:
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            text = font.render(label, True, (255, 255, 255))
            self.screen.blit(text, (rect.x + rect.width // 2 - text.get_width() // 2, rect.y + 12))

    def draw_game_over_buttons(self):
        font = self.ui.font
        buttons = [
            ("Play Again", PADDLE_LEFT_COLOR, pygame.Rect(WIDTH // 2 - 120, 340, 240, 48)),
            ("Exit", PADDLE_RIGHT_COLOR, pygame.Rect(WIDTH // 2 - 120, 420, 240, 48)),
        ]
        for label, color, rect in buttons:
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            text = font.render(label, True, (255, 255, 255))
            self.screen.blit(text, (rect.x + rect.width // 2 - text.get_width() // 2, rect.y + 12))

    def handle_mouse_click(self, pos):
        if self.state == "menu":
            start_rect = pygame.Rect(WIDTH // 2 - 120, 320, 240, 48)
            instructions_rect = pygame.Rect(WIDTH // 2 - 120, 390, 240, 48)
            exit_rect = pygame.Rect(WIDTH // 2 - 120, 460, 240, 48)
            if start_rect.collidepoint(pos):
                self.start_game()
            elif instructions_rect.collidepoint(pos):
                self.state = "instructions"
            elif exit_rect.collidepoint(pos):
                self.running = False
        elif self.state == "paused":
            resume_rect = pygame.Rect(WIDTH // 2 - 120, 320, 240, 48)
            restart_rect = pygame.Rect(WIDTH // 2 - 120, 400, 240, 48)
            menu_rect = pygame.Rect(WIDTH // 2 - 120, 480, 240, 48)
            if resume_rect.collidepoint(pos):
                self.state = "playing"
            elif restart_rect.collidepoint(pos):
                self.start_game()
            elif menu_rect.collidepoint(pos):
                self.state = "menu"
        elif self.state == "game_over":
            play_rect = pygame.Rect(WIDTH // 2 - 120, 340, 240, 48)
            exit_rect = pygame.Rect(WIDTH // 2 - 120, 420, 240, 48)
            if play_rect.collidepoint(pos):
                self.start_game()
            elif exit_rect.collidepoint(pos):
                self.running = False

    def current_winner(self):
        if self.winner is not None:
            return self.winner
        if self.score_left > self.score_right:
            return "Player 1"
        if self.score_right > self.score_left:
            return "Player 2"
        return "Draw"

    def run(self):
        while self.running:
            dt = min(0.03, (pygame.time.get_ticks() / 1000.0 - self.last_time))
            self.last_time = pygame.time.get_ticks() / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
