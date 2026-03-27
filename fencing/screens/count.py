"""Count mode — tally touches on each sensor."""

import time

import pygame
from fencing import config


class CountScreen:
    def __init__(self, app):
        self.app = app
        self.left_count = 0
        self.right_count = 0
        self.session_start = 0.0
        self.cfg = None

    def enter(self):
        self.cfg = self.app.session_config
        self.left_count = 0
        self.right_count = 0
        self.session_start = time.perf_counter()

    def _end_session(self):
        elapsed = time.perf_counter() - self.session_start
        self.app.session_results = {
            "mode": "count",
            "duration": elapsed,
            "left_count": self.left_count,
            "right_count": self.right_count,
        }
        self.app.switch_screen("summary")

    def _check_end(self):
        cfg = self.cfg
        if cfg.touches is not None and (self.left_count + self.right_count) >= cfg.touches:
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
        if left_hit:
            self.left_count += 1
            self.app.buzzer.beep()
        if right_hit:
            self.right_count += 1
            self.app.buzzer.beep()

        if (left_hit or right_hit) and self._check_end():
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
        self._check_end()

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        font = pygame.font.Font(None, int(h * 0.15))
        label_font = pygame.font.Font(None, int(h * 0.06))
        small_font = pygame.font.Font(None, int(h * 0.04))

        half = w // 2

        # Left (red) side
        pygame.draw.rect(surface, config.LEFT_COLOR, (0, 0, half, h))
        count_text = font.render(str(self.left_count), True, config.WHITE)
        label_text = label_font.render(config.LEFT_LABEL, True, config.WHITE)
        surface.blit(count_text, (half // 2 - count_text.get_width() // 2, h * 0.35))
        surface.blit(label_text, (half // 2 - label_text.get_width() // 2, h * 0.15))

        # Right (green) side
        pygame.draw.rect(surface, config.RIGHT_COLOR, (half, 0, half, h))
        count_text = font.render(str(self.right_count), True, config.WHITE)
        label_text = label_font.render(config.RIGHT_LABEL, True, config.WHITE)
        surface.blit(count_text, (half + half // 2 - count_text.get_width() // 2, h * 0.35))
        surface.blit(label_text, (half + half // 2 - label_text.get_width() // 2, h * 0.15))

        # X button (top-right)
        size = int(h * 0.08)
        x_label = small_font.render("X", True, config.WHITE)
        surface.blit(x_label, (w - size // 2 - x_label.get_width() // 2,
                                size // 2 - x_label.get_height() // 2))
