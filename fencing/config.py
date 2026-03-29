from dataclasses import dataclass, asdict
from typing import Optional


# GPIO pin numbers (BCM) for the two FSR sensors
LEFT_SENSOR_PIN = 17
RIGHT_SENSOR_PIN = 27

# Colors (RGB)
RED = (220, 40, 40)
GREEN = (40, 180, 40)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (60, 60, 60)
LIGHT_GRAY = (180, 180, 180)

# Sensor-to-color mapping
LEFT_COLOR = RED
RIGHT_COLOR = GREEN
LEFT_LABEL = "Red"
RIGHT_LABEL = "Green"

# Timing defaults (seconds)
TIMEOUT = 1.0
RESET_TIME_MIN = 3.0
RESET_TIME_MAX = 5.0

# Buzzer
BUZZER_PIN = 18
BUZZER_DURATION = 0.2

# Sensor bounce filtering (seconds)
BOUNCE_TIME = 0.05

# Display
FPS = 60


@dataclass
class SessionConfig:
    mode: str = "reaction"
    duration: Optional[float] = None
    touches: Optional[int] = None
    rounds: Optional[int] = None
    time_limit: Optional[float] = 1.0
    reset_time_min: float = 3.0
    reset_time_max: float = 5.0
    start_delay: Optional[int] = 5

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})

    def auto_name(self):
        """Generate a descriptive name from the config."""
        parts = [self.mode.title()]
        if self.rounds is not None:
            parts.append(f"{self.rounds} rounds")
        if self.touches is not None:
            parts.append(f"{self.touches} touches")
        if self.duration is not None:
            if self.duration >= 60:
                parts.append(f"{int(self.duration // 60)} min")
            else:
                parts.append(f"{int(self.duration)}s")
        if not any([self.rounds, self.touches, self.duration]):
            parts.append("Infinite")
        return " - ".join(parts[:2])
