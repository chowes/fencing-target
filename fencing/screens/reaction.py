"""Reaction mode — flash a color, measure response time."""

import random
import time

import pygame
from fencing import config


class ReactionScreen:
    # States
    IDLE = "idle"
    WAITING = "waiting"
    PROMPTING = "prompting"
    RESULT = "result"

    def __init__(self, app):
        self.app = app
        self.state = self.IDLE
        self.target = None  # "left" or "right"
        self.prompt_time = 0.0
        self.wait_until = 0.0
        self.result_until = 0.0

        # Session stats
        self.attempts = 0
        self.hits = 0
        self.total_time = 0.0

    def enter(self):
        self.state = self.IDLE
        self.attempts = 0
        self.hits = 0
        self.total_time = 0.0
        self._start_waiting()

    def _start_waiting(self):
        self.state = self.WAITING
        delay = random.uniform(config.RESET_TIME_MIN, config.RESET_TIME_MAX)
        self.wait_until = time.perf_counter() + delay

    def _show_prompt(self):
        self.state = self.PROMPTING
        self.target = random.choice(["left", "right"])
        self.prompt_time = time.perf_counter()

    def _record_result(self, hit, reaction_time=None):
        self.attempts += 1
        if hit:
            self.hits += 1
            if reaction_time is not None:
                self.total_time += reaction_time
            self.app.buzzer.beep()
        self.last_hit = hit
        self.last_time = reaction_time
        self.state = self.RESULT
        self.result_until = time.perf_counter() + 1.5

    def handle_event(self, events, left_hit, right_hit):
        if self.state == self.PROMPTING:
            if left_hit or right_hit:
                reaction_time = time.perf_counter() - self.prompt_time
                if self.target == "left":
                    self._record_result(left_hit and not right_hit, reaction_time)
                else:
                    self._record_result(right_hit and not left_hit, reaction_time)

        for event in events:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                screen_w, screen_h = self.app.screen.get_size()
                if event.type == pygame.FINGERDOWN:
                    y = event.y * screen_h
                else:
                    y = event.pos[1]
                if y > screen_h * 0.9:
                    self.app.switch_screen("menu")

    def update(self):
        now = time.perf_counter()
        if self.state == self.WAITING and now >= self.wait_until:
            self._show_prompt()
        elif self.state == self.PROMPTING and (now - self.prompt_time) >= config.TIMEOUT:
            self._record_result(False)
        elif self.state == self.RESULT and now >= self.result_until:
            self._start_waiting()

    def draw(self, surface):
        w, h = surface.get_size()
        small_font = pygame.font.Font(None, int(h * 0.04))

        if self.state == self.WAITING:
            surface.fill(config.BLACK)
            font = pygame.font.Font(None, int(h * 0.08))
            text = font.render("Get ready...", True, config.WHITE)
            surface.blit(text, (w // 2 - text.get_width() // 2, h // 2 - text.get_height() // 2))

        elif self.state == self.PROMPTING:
            color = config.LEFT_COLOR if self.target == "left" else config.RIGHT_COLOR
            surface.fill(color)

        elif self.state == self.RESULT:
            surface.fill(config.BLACK)
            font = pygame.font.Font(None, int(h * 0.10))
            if self.last_hit:
                msg = f"HIT! {self.last_time:.3f}s"
                color = config.GREEN
            else:
                msg = "MISS!"
                color = config.RED
            text = font.render(msg, True, color)
            surface.blit(text, (w // 2 - text.get_width() // 2, h * 0.3))

            # Stats
            stat_font = pygame.font.Font(None, int(h * 0.05))
            accuracy = (self.hits / self.attempts * 100) if self.attempts else 0
            avg_time = (self.total_time / self.hits) if self.hits else 0
            stats = [
                f"Accuracy: {accuracy:.0f}% ({self.hits}/{self.attempts})",
                f"Avg time: {avg_time:.3f}s" if self.hits else "Avg time: --",
            ]
            for i, line in enumerate(stats):
                text = stat_font.render(line, True, config.WHITE)
                surface.blit(text, (w // 2 - text.get_width() // 2, h * 0.50 + i * h * 0.07))

        # Back hint
        hint = small_font.render("Tap here to go back", True, config.LIGHT_GRAY)
        surface.blit(hint, (w // 2 - hint.get_width() // 2, h * 0.93))
