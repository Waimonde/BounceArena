import math
import random
import pygame

from src.settings import WIDTH, HEIGHT


class Particle:
    def __init__(self, x, y, color, velocity, life):
        self.x = x
        self.y = y
        self.color = color
        self.velocity = velocity
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.x += self.velocity[0] * dt
        self.y += self.velocity[1] * dt
        self.life -= dt
        self.velocity = (self.velocity[0] * 0.96, self.velocity[1] * 0.96)

    def draw(self, screen, offset=(0, 0)):
        if self.life <= 0:
            return
        alpha = int(255 * (self.life / self.max_life))
        surface = pygame.Surface((4, 4), pygame.SRCALPHA)
        pygame.draw.circle(surface, (*self.color, alpha), (2, 2), 2)
        screen.blit(surface, (self.x + offset[0], self.y + offset[1]))


class Effects:
    def __init__(self):
        self.particles = []
        self.flash_timer = 0.0
        self.shake_timer = 0.0

    def emit_particles(self, x, y, color, amount=10, speed=220, life=0.4):
        for _ in range(amount):
            angle = random.uniform(0, 2 * 3.14159)
            magnitude = random.uniform(speed * 0.3, speed)
            velocity = (math.cos(angle) * magnitude, math.sin(angle) * magnitude)
            self.particles.append(Particle(x, y, color, velocity, life))

    def flash(self, duration=0.1):
        self.flash_timer = max(self.flash_timer, duration)

    def shake(self, duration=0.15):
        self.shake_timer = max(self.shake_timer, duration)

    def update(self, dt):
        self.particles = [particle for particle in self.particles if particle.life > 0]
        for particle in self.particles:
            particle.update(dt)
        self.flash_timer = max(0.0, self.flash_timer - dt)
        self.shake_timer = max(0.0, self.shake_timer - dt)

    def draw(self, screen, offset=(0, 0)):
        for particle in self.particles:
            particle.draw(screen, offset)

    def screen_offset(self):
        if self.shake_timer > 0:
            magnitude = int(self.shake_timer * 16)
            return (random.randint(-magnitude, magnitude), random.randint(-magnitude, magnitude))
        return (0, 0)
