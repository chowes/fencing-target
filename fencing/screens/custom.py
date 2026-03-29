"""Custom configuration screen — set session parameters and start."""

import pygame
from fencing import config, db
from fencing.config import SessionConfig


class ParamRow:
    def __init__(self, key, label, options, default_index=0, visible=None):
        self.key = key
        self.label = label
        self.options = options  # list of (display_str, value)
        self.index = default_index
        self.visible = visible  # callable(menu) -> bool, or None for always visible

    @property
    def value(self):
        return self.options[self.index][1]

    @property
    def display(self):
        return self.options[self.index][0]

    def prev(self):
        self.index = (self.index - 1) % len(self.options)

    def next(self):
        self.index = (self.index + 1) % len(self.options)


def _is_reaction(menu):
    return menu.rows[0].value == "reaction"


class CustomScreen:
    def __init__(self, app):
        self.app = app
        self.rows = [
            ParamRow("mode", "Mode", [
                ("Count", "count"),
                ("Reaction", "reaction"),
            ], default_index=1),
            ParamRow("duration", "Duration", [
                ("No limit", None),
                ("30s", 30),
                ("1 min", 60),
                ("2 min", 120),
                ("5 min", 300),
                ("10 min", 600),
            ]),
            ParamRow("touches", "Touches", [
                ("No limit", None),
                ("10", 10),
                ("20", 20),
                ("50", 50),
                ("100", 100),
            ]),
            ParamRow("rounds", "Rounds", [
                ("No limit", None),
                ("10", 10),
                ("20", 20),
                ("50", 50),
                ("100", 100),
            ], visible=_is_reaction),
            ParamRow("time_limit", "Time Limit", [
                ("0.5s", 0.5),
                ("0.75s", 0.75),
                ("1s", 1.0),
                ("1.5s", 1.5),
                ("2s", 2.0),
                ("No limit", None),
            ], default_index=2, visible=_is_reaction),
            ParamRow("reset_min", "Reset Min", [
                ("1s", 1.0),
                ("2s", 2.0),
                ("3s", 3.0),
            ], default_index=2, visible=_is_reaction),
            ParamRow("reset_max", "Reset Max", [
                ("3s", 3.0),
                ("4s", 4.0),
                ("5s", 5.0),
                ("7s", 7.0),
            ], default_index=1, visible=_is_reaction),
            ParamRow("start_delay", "Start Delay", [
                ("None", None),
                ("3s", 3),
                ("5s", 5),
                ("10s", 10),
            ], default_index=2),
        ]
        self._row_by_key = {r.key: r for r in self.rows}

    def _visible_rows(self):
        return [r for r in self.rows if r.visible is None or r.visible(self)]

    def _enforce_reset_constraint(self, changed_key):
        rmin = self._row_by_key["reset_min"]
        rmax = self._row_by_key["reset_max"]
        if changed_key == "reset_min" and rmax.value <= rmin.value:
            # Bump max up until it's greater than min
            while rmax.value <= rmin.value:
                rmax.next()
        elif changed_key == "reset_max" and rmax.value <= rmin.value:
            # Bump min down until it's less than max
            while rmax.value <= rmin.value:
                rmin.prev()

    def _build_config(self):
        r = self._row_by_key
        return SessionConfig(
            mode=r["mode"].value,
            duration=r["duration"].value,
            touches=r["touches"].value,
            rounds=r["rounds"].value if r["mode"].value == "reaction" else None,
            time_limit=r["time_limit"].value if r["mode"].value == "reaction" else None,
            reset_time_min=r["reset_min"].value if r["mode"].value == "reaction" else config.RESET_TIME_MIN,
            reset_time_max=r["reset_max"].value if r["mode"].value == "reaction" else config.RESET_TIME_MAX,
            start_delay=r["start_delay"].value,
        )

    def enter(self):
        pass

    def _get_touch_pos(self, event):
        w, h = self.app.screen.get_size()
        if event.type == pygame.FINGERDOWN:
            return event.x * w, event.y * h
        return event.pos

    def handle_event(self, events, left_hit, right_hit):
        w, h = self.app.screen.get_size()
        for event in events:
            if event.type not in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                continue
            x, y = self._get_touch_pos(event)

            # Back button (top-right)
            size = int(h * 0.08)
            if x >= w - size and y <= size:
                self.app.switch_screen("menu")
                return

            # Buttons
            start_rect, save_rect = self._bottom_rects(w, h)
            if start_rect.collidepoint(x, y):
                self.app.session_config = self._build_config()
                self.app.workout_id = None
                cfg = self.app.session_config
                if cfg.start_delay is not None:
                    self.app.switch_screen("countdown")
                else:
                    self.app.switch_screen(cfg.mode)
                return
            if save_rect.collidepoint(x, y):
                cfg = self._build_config()
                db.save_workout(cfg.auto_name(), cfg)
                self.app.switch_screen("menu")
                return

            # Parameter rows
            visible = self._visible_rows()
            row_h = int(h * 0.08)
            top_y = int(h * 0.12)
            arrow_w = int(w * 0.12)
            for i, row in enumerate(visible):
                ry = top_y + i * int(row_h * 1.3)
                # Left arrow
                if pygame.Rect(0, ry, arrow_w, row_h).collidepoint(x, y):
                    row.prev()
                    if row.key in ("reset_min", "reset_max"):
                        self._enforce_reset_constraint(row.key)
                    return
                # Right arrow
                if pygame.Rect(w - arrow_w, ry, arrow_w, row_h).collidepoint(x, y):
                    row.next()
                    if row.key in ("reset_min", "reset_max"):
                        self._enforce_reset_constraint(row.key)
                    return

    def update(self):
        pass

    def _bottom_rects(self, w, h):
        btn_h = int(h * 0.10)
        btn_y = h - btn_h - int(h * 0.02)
        gap = int(w * 0.02)
        half_w = (w * 0.8 - gap) / 2
        left_x = w * 0.1
        start_rect = pygame.Rect(left_x, btn_y, half_w, btn_h)
        save_rect = pygame.Rect(left_x + half_w + gap, btn_y, half_w, btn_h)
        return start_rect, save_rect

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        title_font = pygame.font.Font(None, int(h * 0.07))
        row_font = pygame.font.Font(None, int(h * 0.055))
        arrow_font = pygame.font.Font(None, int(h * 0.07))
        small_font = pygame.font.Font(None, int(h * 0.04))

        # Title
        title = title_font.render("Fencing Target", True, config.WHITE)
        surface.blit(title, (w // 2 - title.get_width() // 2, int(h * 0.02)))

        # Back button (top-right)
        size = int(h * 0.08)
        back_label = small_font.render("<", True, config.LIGHT_GRAY)
        surface.blit(back_label, (w - size // 2 - back_label.get_width() // 2,
                                   size // 2 - back_label.get_height() // 2))

        # Parameter rows
        visible = self._visible_rows()
        row_h = int(h * 0.08)
        top_y = int(h * 0.12)
        arrow_w = int(w * 0.12)

        for i, row in enumerate(visible):
            ry = top_y + i * int(row_h * 1.3)

            # Left arrow
            left_rect = pygame.Rect(0, ry, arrow_w, row_h)
            pygame.draw.rect(surface, config.GRAY, left_rect)
            arrow = arrow_font.render("<", True, config.WHITE)
            surface.blit(arrow, (left_rect.centerx - arrow.get_width() // 2,
                                  left_rect.centery - arrow.get_height() // 2))

            # Right arrow
            right_rect = pygame.Rect(w - arrow_w, ry, arrow_w, row_h)
            pygame.draw.rect(surface, config.GRAY, right_rect)
            arrow = arrow_font.render(">", True, config.WHITE)
            surface.blit(arrow, (right_rect.centerx - arrow.get_width() // 2,
                                  right_rect.centery - arrow.get_height() // 2))

            # Label
            label = row_font.render(row.label, True, config.LIGHT_GRAY)
            label_x = arrow_w + int(w * 0.03)
            surface.blit(label, (label_x, ry + row_h // 2 - label.get_height() // 2))

            # Value
            val = row_font.render(row.display, True, config.WHITE)
            val_x = w - arrow_w - int(w * 0.03) - val.get_width()
            surface.blit(val, (val_x, ry + row_h // 2 - val.get_height() // 2))

        # Bottom buttons
        btn_font = pygame.font.Font(None, int(h * 0.055))
        start_rect, save_rect = self._bottom_rects(w, h)

        pygame.draw.rect(surface, config.GREEN, start_rect, border_radius=12)
        start_label = btn_font.render("Start", True, config.WHITE)
        surface.blit(start_label, (start_rect.centerx - start_label.get_width() // 2,
                                    start_rect.centery - start_label.get_height() // 2))

        pygame.draw.rect(surface, config.GRAY, save_rect, border_radius=12)
        save_label = btn_font.render("Save Workout", True, config.WHITE)
        surface.blit(save_label, (save_rect.centerx - save_label.get_width() // 2,
                                   save_rect.centery - save_label.get_height() // 2))
