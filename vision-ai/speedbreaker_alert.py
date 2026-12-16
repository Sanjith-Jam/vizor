"""Class-aware speed breaker warnings, independent of pothole cloud reports."""
from collections import deque
import shutil
import subprocess

MESSAGE = 'Alert: speed breaker ahead'

def speedbreaker_classes(names):
    return [int(i) for i, name in names.items()
            if str(name).lower().replace('_', '').replace('-', '').replace(' ', '')
            in ('speedbreaker', 'speedbreakers', 'speedbump', 'speedbumps', 'speedhump')]

class SpeedbreakerAlert:
    def __init__(self, frames=5, hits=3, cooldown=5):
        self.window = deque(maxlen=frames)
        self.hits = hits
        self.cooldown = cooldown
        self.last_alert = float('-inf')

    def update(self, detected, now):
        self.window.append(bool(detected))
        if detected and sum(self.window) >= self.hits and now-self.last_alert >= self.cooldown:
            self.last_alert = now
            return True
        return False

def speak_warning():
    executable = shutil.which('espeak-ng') or shutil.which('espeak')
    if executable:
        subprocess.Popen([executable, MESSAGE], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
