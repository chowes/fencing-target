"""Main menu — preset workouts, saved workouts, and custom option."""

import pygame
from fencing import config, db
from fencing.config import SessionConfig

PRESETS = [
    ("Count - Infinite", SessionConfig(mode="count", start_delay=None)),
    ("Count - 100 Touches", SessionConfig(mode="count", touches=100, start_delay=None)),
    ("Reaction - 20 Rounds", SessionConfig(mode="reaction", rounds=20)),
]


class MenuScreen:
    def __init__(self, app):
        self.app = app
        self.saved_workouts = []
        self.scroll_offset = 0

    def enter(self):
        self.saved_workouts = db.load_workouts()
        self.scroll_offset = 0

    def _get_touch_pos(self, event):
        w, h = self.app.screen.get_size()
        if event.type == pygame.FINGERDOWN:
            return event.x * w, event.y * h
        return event.pos

    def _all_buttons(self):
        """Return list of (label, action_type, data) for all menu items."""
        buttons = []
        for label, cfg in PRESETS:
            buttons.append((label, "preset", cfg))
        for wk in self.saved_workouts:
            buttons.append((wk["name"], "saved", wk))
        buttons.append(("Custom", "custom", None))
        return buttons

    def _layout(self, w, h):
        """Return list of (label, rect, action_type, data, del_rect_or_none)."""
        buttons = self._all_buttons()
        btn_h = int(h * 0.11)
        gap = int(h * 0.02)
        top_y = int(h * 0.11)
        max_y = h - int(h * 0.02)
        del_w = int(w * 0.08)

        result = []
        for i, (label, action_type, data) in enumerate(buttons):
            y = top_y + i * (btn_h + gap) - self.scroll_offset
            if y + btn_h < top_y or y > max_y:
                continue
            btn_w = w * 0.8
            btn_x = w * 0.1
            rect = pygame.Rect(btn_x, y, btn_w, btn_h)
            del_rect = None
            if action_type == "saved":
                # Shrink button to make room for delete
                rect = pygame.Rect(btn_x, y, btn_w - del_w - gap, btn_h)
                del_rect = pygame.Rect(btn_x + btn_w - del_w, y, del_w, btn_h)
            result.append((label, rect, action_type, data, del_rect))

        quit_size = int(h * 0.08)
        quit_rect = pygame.Rect(w - quit_size, 0, quit_size, quit_size)
        return result, quit_rect

    def _start_session(self, cfg, workout_id=None):
        self.app.session_config = cfg
        self.app.workout_id = workout_id
        if cfg.start_delay is not None:
            self.app.switch_screen("countdown")
        else:
            self.app.switch_screen(cfg.mode)

    def handle_event(self, events, left_hit, right_hit):
        w, h = self.app.screen.get_size()
        items, quit_rect = self._layout(w, h)

        for event in events:
            if event.type not in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                continue
            x, y = self._get_touch_pos(event)

            if quit_rect.collidepoint(x, y):
                self.app.running = False
                return

            for label, rect, action_type, data, del_rect in items:
                if del_rect and del_rect.collidepoint(x, y):
                    db.delete_workout(data["id"])
                    self.saved_workouts = db.load_workouts()
                    return
                if rect.collidepoint(x, y):
                    if action_type == "preset":
                        self._start_session(data)
                    elif action_type == "saved":
                        self._start_session(data["config"], data["id"])
                    elif action_type == "custom":
                        self.app.switch_screen("custom")
                    return

        # Scroll support
        for event in events:
            if event.type == pygame.MOUSEWHEEL:
                self.scroll_offset = max(0, self.scroll_offset - event.y * 30)

    def update(self):
        pass

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        title_font = pygame.font.Font(None, int(h * 0.07))
        btn_font = pygame.font.Font(None, int(h * 0.055))
        small_font = pygame.font.Font(None, int(h * 0.04))
        del_font = pygame.font.Font(None, int(h * 0.05))

        # Title
        title = title_font.render("Fencing Target", True, config.WHITE)
        surface.blit(title, (w // 2 - title.get_width() // 2, int(h * 0.02)))

        # Buttons
        items, quit_rect = self._layout(w, h)
        for label, rect, action_type, data, del_rect in items:
            pygame.draw.rect(surface, config.GRAY, rect, border_radius=12)
            text = btn_font.render(label, True, config.WHITE)
            surface.blit(text, (rect.centerx - text.get_width() // 2,
                                rect.centery - text.get_height() // 2))
            if del_rect:
                pygame.draw.rect(surface, config.RED, del_rect, border_radius=8)
                x_text = del_font.render("X", True, config.WHITE)
                surface.blit(x_text, (del_rect.centerx - x_text.get_width() // 2,
                                       del_rect.centery - x_text.get_height() // 2))

        # Quit button (top-right)
        x_label = small_font.render("X", True, config.LIGHT_GRAY)
        surface.blit(x_label, (quit_rect.centerx - x_label.get_width() // 2,
                                quit_rect.centery - x_label.get_height() // 2))
