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
                w, h = self.app.screen.get_size()
                if event.type == pygame.FINGERDOWN:
                    x = event.x * w
                    y = event.y * h
                else:
                    x, y = event.pos

                count_rect = pygame.Rect(w * 0.1, h * 0.15, w * 0.8, h * 0.3)
                reaction_rect = pygame.Rect(w * 0.1, h * 0.50, w * 0.8, h * 0.3)
                quit_rect = pygame.Rect(w - h * 0.1, 0, h * 0.1, h * 0.1)

                if count_rect.collidepoint(x, y):
                    self.app.switch_screen("count")
                elif reaction_rect.collidepoint(x, y):
                    self.app.switch_screen("reaction")
                elif quit_rect.collidepoint(x, y):
                    self.app.running = False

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

        # Count mode button
        btn_rect = pygame.Rect(w * 0.1, h * 0.15, w * 0.8, h * 0.3)
        pygame.draw.rect(surface, config.GRAY, btn_rect, border_radius=12)
        label = font.render("Count Mode", True, config.WHITE)
        surface.blit(
            label,
            (btn_rect.centerx - label.get_width() // 2,
             btn_rect.centery - label.get_height() // 2),
        )

        # Reaction mode button
        btn_rect = pygame.Rect(w * 0.1, h * 0.50, w * 0.8, h * 0.3)
        pygame.draw.rect(surface, config.GRAY, btn_rect, border_radius=12)
        label = font.render("Reaction Mode", True, config.WHITE)
        surface.blit(
            label,
            (btn_rect.centerx - label.get_width() // 2,
             btn_rect.centery - label.get_height() // 2),
        )

        # X button (top-right corner)
        size = int(h * 0.1)
        quit_rect = pygame.Rect(w - size, 0, size, size)
        x_label = font.render("X", True, config.LIGHT_GRAY)
        surface.blit(
            x_label,
            (quit_rect.centerx - x_label.get_width() // 2,
             quit_rect.centery - x_label.get_height() // 2),
        )
