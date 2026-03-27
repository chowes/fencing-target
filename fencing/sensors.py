"""Sensor abstraction — gpiozero on RPi, keyboard fallback on dev machines."""

import pygame
from fencing import config


def _check_touch(events):
    """Check for touch/click on left or right half of screen."""
    left = False
    right = False
    if events:
        display = pygame.display.get_surface()
        if display is None:
            return False, False
        w = display.get_width()
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.pos[0] < w / 2:
                    left = True
                else:
                    right = True
            elif event.type == pygame.FINGERDOWN:
                if event.x < 0.5:
                    left = True
                else:
                    right = True
    return left, right

try:
    from gpiozero import Button

    class Sensors:
        def __init__(self):
            self.left = Button(
                config.LEFT_SENSOR_PIN,
                pull_up=True,
                bounce_time=config.BOUNCE_TIME,
            )
            self.right = Button(
                config.RIGHT_SENSOR_PIN,
                pull_up=True,
                bounce_time=config.BOUNCE_TIME,
            )
            self._left_pressed = False
            self._right_pressed = False
            self.left.when_pressed = self._on_left
            self.right.when_pressed = self._on_right

        def _on_left(self):
            self._left_pressed = True

        def _on_right(self):
            self._right_pressed = True

        def poll(self, events=None):
            """Return which sensors were pressed since last poll.

            Returns (left_hit, right_hit) booleans, then resets.
            Also checks for touch/click on left/right half of screen.
            """
            left, right = self._left_pressed, self._right_pressed
            self._left_pressed = False
            self._right_pressed = False
            l2, r2 = _check_touch(events)
            return left or l2, right or r2

        def close(self):
            self.left.close()
            self.right.close()

except (ImportError, Exception):
    # Fallback: use keyboard keys R (left/red) and G (right/green)
    class Sensors:
        def __init__(self):
            pass

        def poll(self, events=None):
            """Check pygame events for R/G key presses and touch/click."""
            left = False
            right = False
            if events:
                for event in events:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            left = True
                        elif event.key == pygame.K_g:
                            right = True
            l2, r2 = _check_touch(events)
            return left or l2, right or r2

        def close(self):
            pass
