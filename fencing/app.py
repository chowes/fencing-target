"""Main application — Pygame init, screen management, main loop."""

import pygame
from fencing import config, db
from fencing.sensors import Sensors

try:
    from gpiozero import Buzzer as _Buzzer

    class Buzzer:
        def __init__(self):
            self._buzzer = _Buzzer(config.BUZZER_PIN)

        def beep(self, duration=config.BUZZER_DURATION):
            self._buzzer.beep(on_time=duration, off_time=0, n=1)

        def close(self):
            self._buzzer.close()

except (ImportError, Exception):
    class Buzzer:
        def beep(self, duration=config.BUZZER_DURATION):
            pass

        def close(self):
            pass

from fencing.screens.menu import MenuScreen
from fencing.screens.custom import CustomScreen
from fencing.screens.count import CountScreen
from fencing.screens.reaction import ReactionScreen
from fencing.screens.countdown import CountdownScreen
from fencing.screens.summary import SummaryScreen


class App:
    def __init__(self):
        pygame.init()
        info = pygame.display.Info()
        self.screen = pygame.display.set_mode(
            (info.current_w, info.current_h), pygame.FULLSCREEN
        )
        pygame.display.set_caption("Fencing Target")
        self.clock = pygame.time.Clock()
        self.sensors = Sensors()
        self.buzzer = Buzzer()
        self.running = True
        self.session_config = None
        self.session_results = None
        self.workout_id = None
        self.db = db.get_db()

        self.screens = {
            "menu": MenuScreen(self),
            "custom": CustomScreen(self),
            "count": CountScreen(self),
            "reaction": ReactionScreen(self),
            "countdown": CountdownScreen(self),
            "summary": SummaryScreen(self),
        }
        self.current_screen = self.screens["menu"]

    def switch_screen(self, name):
        self.current_screen = self.screens[name]
        self.current_screen.enter()

    def run(self):
        try:
            self.current_screen.enter()
            while self.running:
                events = pygame.event.get()
                for event in events:
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.running = False

                left_hit, right_hit = self.sensors.poll(events)
                self.current_screen.handle_event(events, left_hit, right_hit)
                self.current_screen.update()
                self.current_screen.draw(self.screen)
                pygame.display.flip()
                self.clock.tick(config.FPS)
        finally:
            self.sensors.close()
            self.buzzer.close()
            pygame.quit()


def run():
    App().run()
