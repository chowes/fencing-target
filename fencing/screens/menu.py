"""Main menu — preset workouts and custom option."""

import pygame
from fencing import config
from fencing.config import SessionConfig

PRESETS = [
    ("Count - Infinite", SessionConfig(mode="count", start_delay=None)),
    ("Count - 100 Touches", SessionConfig(mode="count", touches=100, start_delay=None)),
    ("Reaction - 20 Rounds", SessionConfig(mode="reaction", rounds=20)),
]


class MenuScreen:
    def __init__(self, app):
        self.app = app

    def enter(self):
        pass

    def _get_touch_pos(self, event):
        w, h = self.app.screen.get_size()
        if event.type == pygame.FINGERDOWN:
            return event.x * w, event.y * h
        return event.pos

    def _layout(self, w, h):
        """Return list of (label, rect) for presets + custom, plus quit_rect."""
        count = len(PRESETS) + 1  # +1 for Custom
        btn_h = int(h * 0.12)
        gap = int(h * 0.03)
        total = count * btn_h + (count - 1) * gap
        top_y = int(h * 0.12) + (int(h * 0.75) - total) // 2

        buttons = []
        for i, (label, _) in enumerate(PRESETS):
            y = top_y + i * (btn_h + gap)
            buttons.append((label, pygame.Rect(w * 0.1, y, w * 0.8, btn_h)))

        # Custom button
        y = top_y + len(PRESETS) * (btn_h + gap)
        buttons.append(("Custom", pygame.Rect(w * 0.1, y, w * 0.8, btn_h)))

        quit_size = int(h * 0.08)
        quit_rect = pygame.Rect(w - quit_size, 0, quit_size, quit_size)
        return buttons, quit_rect

    def _start_session(self, cfg):
        self.app.session_config = cfg
        if cfg.start_delay is not None:
            self.app.switch_screen("countdown")
        else:
            self.app.switch_screen(cfg.mode)

    def handle_event(self, events, left_hit, right_hit):
        w, h = self.app.screen.get_size()
        buttons, quit_rect = self._layout(w, h)

        for event in events:
            if event.type not in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                continue
            x, y = self._get_touch_pos(event)

            if quit_rect.collidepoint(x, y):
                self.app.running = False
                return

            for i, (label, rect) in enumerate(buttons):
                if rect.collidepoint(x, y):
                    if i < len(PRESETS):
                        self._start_session(PRESETS[i][1])
                    else:
                        self.app.switch_screen("custom")
                    return

    def update(self):
        pass

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        title_font = pygame.font.Font(None, int(h * 0.08))
        btn_font = pygame.font.Font(None, int(h * 0.06))
        small_font = pygame.font.Font(None, int(h * 0.04))

        # Title
        title = title_font.render("Fencing Target", True, config.WHITE)
        surface.blit(title, (w // 2 - title.get_width() // 2, int(h * 0.03)))

        # Buttons
        buttons, quit_rect = self._layout(w, h)
        for i, (label, rect) in enumerate(buttons):
            color = config.GRAY if i < len(PRESETS) else config.GRAY
            pygame.draw.rect(surface, color, rect, border_radius=12)
            text = btn_font.render(label, True, config.WHITE)
            surface.blit(text, (rect.centerx - text.get_width() // 2,
                                rect.centery - text.get_height() // 2))

        # X button (top-right)
        x_label = small_font.render("X", True, config.LIGHT_GRAY)
        surface.blit(x_label, (quit_rect.centerx - x_label.get_width() // 2,
                                quit_rect.centery - x_label.get_height() // 2))
