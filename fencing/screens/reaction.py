"""Reaction mode — flash a color, measure response time."""

import random
import time

import pygame
from fencing import config


class ReactionScreen:
    WAITING = "waiting"
    PROMPTING = "prompting"
    RESULT = "result"

    def __init__(self, app):
        self.app = app
        self.state = self.WAITING
        self.target = None
        self.prompt_time = 0.0
        self.wait_until = 0.0
        self.result_until = 0.0
        self.session_start = 0.0
        self.cfg = None

        self.attempts = 0
        self.hits = 0
        self.total_time = 0.0
        self.last_hit = False
        self.last_time = None

    def enter(self):
        self.cfg = self.app.session_config
        self.attempts = 0
        self.hits = 0
        self.total_time = 0.0
        self.session_start = time.perf_counter()
        self._start_waiting()

    def _start_waiting(self):
        self.state = self.WAITING
        delay = random.uniform(self.cfg.reset_time_min, self.cfg.reset_time_max)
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

    def _end_session(self):
        elapsed = time.perf_counter() - self.session_start
        accuracy = (self.hits / self.attempts * 100) if self.attempts else 0
        avg_time = (self.total_time / self.hits) if self.hits else None
        self.app.session_results = {
            "mode": "reaction",
            "duration": elapsed,
            "attempts": self.attempts,
            "hits": self.hits,
            "accuracy": accuracy,
            "avg_time": avg_time,
        }
        self.app.switch_screen("summary")

    def _check_end(self):
        cfg = self.cfg
        if cfg.touches is not None and self.hits >= cfg.touches:
            self._end_session()
            return True
        if cfg.rounds is not None and self.attempts >= cfg.rounds:
            self._end_session()
            return True
        if cfg.duration is not None and (time.perf_counter() - self.session_start) >= cfg.duration:
            self._end_session()
            return True
        return False

    def _get_touch_pos(self, event):
        w, h = self.app.screen.get_size()
        if event.type == pygame.FINGERDOWN:
            return event.x * w, event.y * h
        return event.pos

    def handle_event(self, events, left_hit, right_hit):
        if self.state == self.PROMPTING:
            if left_hit or right_hit:
                reaction_time = time.perf_counter() - self.prompt_time
                if self.target == "left":
                    self._record_result(left_hit and not right_hit, reaction_time)
                else:
                    self._record_result(right_hit and not left_hit, reaction_time)
                if self._check_end():
                    return

        # X button (top-right) to abort
        w, h = self.app.screen.get_size()
        size = int(h * 0.08)
        for event in events:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                x, y = self._get_touch_pos(event)
                if x >= w - size and y <= size:
                    self.app.switch_screen("menu")

    def update(self):
        now = time.perf_counter()
        if self.state == self.WAITING:
            if self._check_end():
                return
            if now >= self.wait_until:
                self._show_prompt()
        elif self.state == self.PROMPTING:
            timeout = self.cfg.time_limit
            if timeout is not None and (now - self.prompt_time) >= timeout:
                self._record_result(False)
                if self._check_end():
                    return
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

        # X button (top-right)
        x_label = small_font.render("X", True, config.LIGHT_GRAY)
        size = int(h * 0.08)
        surface.blit(x_label, (w - size // 2 - x_label.get_width() // 2,
                                size // 2 - x_label.get_height() // 2))
