"""Main menu — touch/click to select a mode."""

import pygame
from fencing import config


class MenuScreen:
    def __init__(self, app):
        self.app = app

    def enter(self):
        pass

    def handle_event(self, events, left_hit, right_hit):
        for event in events:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                screen_w, screen_h = self.app.screen.get_size()
                if event.type == pygame.FINGERDOWN:
                    x = event.x * screen_w
                    y = event.y * screen_h
                else:
                    x, y = event.pos

                # Top half = count mode, bottom half = reaction mode
                if y < screen_h / 2:
                    self.app.switch_screen("count")
                else:
                    self.app.switch_screen("reaction")

    def update(self):
        pass

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        font = pygame.font.Font(None, int(h * 0.08))
        small_font = pygame.font.Font(None, int(h * 0.04))

        # Title
        title = font.render("Fencing Target", True, config.WHITE)
        surface.blit(title, (w // 2 - title.get_width() // 2, int(h * 0.05)))

        # Count mode button (top half)
        btn_rect = pygame.Rect(w * 0.1, h * 0.18, w * 0.8, h * 0.32)
        pygame.draw.rect(surface, config.GRAY, btn_rect, border_radius=12)
        label = font.render("Count Mode", True, config.WHITE)
        surface.blit(
            label,
            (btn_rect.centerx - label.get_width() // 2,
             btn_rect.centery - label.get_height() // 2),
        )

        # Reaction mode button (bottom half)
        btn_rect = pygame.Rect(w * 0.1, h * 0.55, w * 0.8, h * 0.32)
        pygame.draw.rect(surface, config.GRAY, btn_rect, border_radius=12)
        label = font.render("Reaction Mode", True, config.WHITE)
        surface.blit(
            label,
            (btn_rect.centerx - label.get_width() // 2,
             btn_rect.centery - label.get_height() // 2),
        )

        # Hint
        hint = small_font.render("ESC to quit", True, config.LIGHT_GRAY)
        surface.blit(hint, (w // 2 - hint.get_width() // 2, int(h * 0.93)))
