"""Countdown screen — visual and audible countdown before session starts."""

import math
import time

import pygame
from fencing import config


class CountdownScreen:
    def __init__(self, app):
        self.app = app
        self.start_time = 0.0
        self.delay = 0
        self.last_beeped = -1

    def enter(self):
        self.delay = self.app.session_config.start_delay
        self.start_time = time.perf_counter()
        self.last_beeped = -1

    def handle_event(self, events, left_hit, right_hit):
        pass

    def update(self):
        elapsed = time.perf_counter() - self.start_time
        remaining = self.delay - elapsed

        if remaining <= 0:
            # GO — long beep, start session
            self.app.buzzer.beep(0.5)
            self.app.switch_screen(self.app.session_config.mode)
            return

        second = math.ceil(remaining)
        if second <= 3 and second != self.last_beeped:
            self.last_beeped = second
            self.app.buzzer.beep(0.1)

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        elapsed = time.perf_counter() - self.start_time
        remaining = self.delay - elapsed
        second = max(1, math.ceil(remaining))

        font = pygame.font.Font(None, int(h * 0.4))
        text = font.render(str(second), True, config.WHITE)
        surface.blit(text, (w // 2 - text.get_width() // 2,
                            h // 2 - text.get_height() // 2))
