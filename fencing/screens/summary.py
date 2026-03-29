"""Summary screen — show session results after completion."""

import time

import pygame
from fencing import config, db


class SummaryScreen:
    def __init__(self, app):
        self.app = app
        self.beep2_time = None
        self.saved = False

    def enter(self):
        self.app.buzzer.beep(0.1)
        self.beep2_time = time.perf_counter() + 0.3
        self.saved = False

    def _get_touch_pos(self, event):
        w, h = self.app.screen.get_size()
        if event.type == pygame.FINGERDOWN:
            return event.x * w, event.y * h
        return event.pos

    def handle_event(self, events, left_hit, right_hit):
        w, h = self.app.screen.get_size()
        done_rect, save_rect = self._button_rects(w, h)
        for event in events:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                x, y = self._get_touch_pos(event)
                if done_rect.collidepoint(x, y):
                    self.app.switch_screen("menu")
                elif save_rect.collidepoint(x, y) and not self.saved:
                    self._save()

    def _save(self):
        db.save_session(
            self.app.workout_id,
            self.app.session_config,
            self.app.session_results,
        )
        self.saved = True

    def update(self):
        if self.beep2_time and time.perf_counter() >= self.beep2_time:
            self.app.buzzer.beep(0.1)
            self.beep2_time = None

    def _button_rects(self, w, h):
        btn_h = int(h * 0.10)
        btn_y = h - btn_h - int(h * 0.02)
        gap = int(w * 0.02)
        half_w = (w * 0.8 - gap) / 2
        left_x = w * 0.1
        done_rect = pygame.Rect(left_x, btn_y, half_w, btn_h)
        save_rect = pygame.Rect(left_x + half_w + gap, btn_y, half_w, btn_h)
        return done_rect, save_rect

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)
        r = self.app.session_results
        if not r:
            return

        title_font = pygame.font.Font(None, int(h * 0.08))
        stat_font = pygame.font.Font(None, int(h * 0.06))
        btn_font = pygame.font.Font(None, int(h * 0.06))

        # Title
        title = title_font.render("Session Complete", True, config.WHITE)
        surface.blit(title, (w // 2 - title.get_width() // 2, int(h * 0.05)))

        # Stats
        lines = []
        duration = r.get("duration", 0)
        mins, secs = divmod(int(duration), 60)
        lines.append(f"Duration: {mins}:{secs:02d}")

        if r["mode"] == "count":
            left = r.get("left_count", 0)
            right = r.get("right_count", 0)
            lines.append(f"Total touches: {left + right}")
            lines.append(f"{config.LEFT_LABEL}: {left}  |  {config.RIGHT_LABEL}: {right}")
        else:
            attempts = r.get("attempts", 0)
            hits = r.get("hits", 0)
            accuracy = r.get("accuracy", 0)
            avg_time = r.get("avg_time")
            lines.append(f"Rounds: {attempts}")
            lines.append(f"Hits: {hits}  |  Misses: {attempts - hits}")
            lines.append(f"Accuracy: {accuracy:.0f}%")
            if avg_time is not None:
                lines.append(f"Avg response: {avg_time:.3f}s")
            else:
                lines.append("Avg response: --")

        y = int(h * 0.20)
        for line in lines:
            text = stat_font.render(line, True, config.WHITE)
            surface.blit(text, (w // 2 - text.get_width() // 2, y))
            y += int(h * 0.09)

        # Buttons
        done_rect, save_rect = self._button_rects(w, h)

        pygame.draw.rect(surface, config.GREEN, done_rect, border_radius=12)
        done_label = btn_font.render("Done", True, config.WHITE)
        surface.blit(done_label, (done_rect.centerx - done_label.get_width() // 2,
                                   done_rect.centery - done_label.get_height() // 2))

        save_color = config.GRAY if self.saved else config.GREEN
        save_text = "Saved" if self.saved else "Save"
        pygame.draw.rect(surface, save_color, save_rect, border_radius=12)
        save_label = btn_font.render(save_text, True, config.WHITE)
        surface.blit(save_label, (save_rect.centerx - save_label.get_width() // 2,
                                   save_rect.centery - save_label.get_height() // 2))
