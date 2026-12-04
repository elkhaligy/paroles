class FakePlayer:
    """A MusicPlayer that records commands and changes only when a test says so."""

    def __init__(self):
        self.is_running = True
        self.is_playing = False
        self.current_track = None
        self.position_seconds = 0.0
        self.commands = []
        self._listeners = []

    def subscribe(self, on_playback_changed):
        self._listeners.append(on_playback_changed)

    def toggle_playback(self):
        self.commands.append("toggle_playback")

    def play_from(self, position_seconds):
        self.commands.append(("play_from", position_seconds))

    def change(self, **attributes):
        for name, value in attributes.items():
            setattr(self, name, value)
        for on_playback_changed in self._listeners:
            on_playback_changed()
