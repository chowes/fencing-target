#!/usr/bin/env python3
"""Sweep frequencies to find the buzzer's loudest range."""

import time
from gpiozero import TonalBuzzer
from gpiozero.tones import Tone

BUZZER_PIN = 18

buzzer = TonalBuzzer(BUZZER_PIN)

min_freq = int(buzzer.min_tone.frequency)
max_freq = int(buzzer.max_tone.frequency)
freqs = list(range(min_freq, max_freq + 1, 20))

print(f"Device range: {buzzer.min_tone} - {buzzer.max_tone}")
print()

try:
    for freq in freqs:
        try:
            buzzer.play(Tone(freq))
            print(f"{freq:>5} Hz  ✓", flush=True)
            time.sleep(0.5)
            buzzer.stop()
            time.sleep(0.1)
        except ValueError:
            print(f"{freq:>5} Hz  SKIPPED (out of range)", flush=True)

    print("\nNote which frequency sounded loudest.")
finally:
    buzzer.stop()
    buzzer.close()
