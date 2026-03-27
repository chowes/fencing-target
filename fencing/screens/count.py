"""Count mode — tally touches on each sensor."""

import pygame
from fencing import config


class CountScreen:
    def __init__(self, app):
        self.app = app
        self.left_count = 0
        self.right_count = 0

    def enter(self):
        self.left_count = 0
        self.right_count = 0

    def handle_event(self, events, left_hit, right_hit):
        if left_hit:
            self.left_count += 1
            self.app.buzzer.beep()
        if right_hit:
            self.right_count += 1
            self.app.buzzer.beep()

        for event in events:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                screen_w, screen_h = self.app.screen.get_size()
                if event.type == pygame.FINGERDOWN:
                    y = event.y * screen_h
                else:
                    y = event.pos[1]
                # Tap bottom 10% to go back
                if y > screen_h * 0.9:
                    self.app.switch_screen("menu")

    def update(self):
        pass

    def draw(self, surface):
        w, h = surface.get_size()
        surface.fill(config.BLACK)

        font = pygame.font.Font(None, int(h * 0.15))
        label_font = pygame.font.Font(None, int(h * 0.06))
        small_font = pygame.font.Font(None, int(h * 0.04))

        half = w // 2

        # Left (red) side
        pygame.draw.rect(surface, config.LEFT_COLOR, (0, 0, half, h * 0.85))
        count_text = font.render(str(self.left_count), True, config.WHITE)
        label_text = label_font.render(config.LEFT_LABEL, True, config.WHITE)
        surface.blit(count_text, (half // 2 - count_text.get_width() // 2, h * 0.35))
        surface.blit(label_text, (half // 2 - label_text.get_width() // 2, h * 0.15))

        # Right (green) side
        pygame.draw.rect(surface, config.RIGHT_COLOR, (half, 0, half, h * 0.85))
        count_text = font.render(str(self.right_count), True, config.WHITE)
        label_text = label_font.render(config.RIGHT_LABEL, True, config.WHITE)
        surface.blit(count_text, (half + half // 2 - count_text.get_width() // 2, h * 0.35))
        surface.blit(label_text, (half + half // 2 - label_text.get_width() // 2, h * 0.15))

        # Back hint
        hint = small_font.render("Tap here to go back", True, config.LIGHT_GRAY)
        surface.blit(hint, (w // 2 - hint.get_width() // 2, h * 0.93))
