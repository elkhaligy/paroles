from gi.repository import Adw, Gdk, Graphene, Gsk, Gtk

from paroles.user_interface.playback.components.softened_cover import create_softened_cover

COVER_CHANGE_MS = 1200
# The square leaves room for the gradient on every side. Spotify's covers are 640 pixels wide.
SHARE_OF_WIDTH = 0.94
SHARE_OF_HEIGHT = 0.72
LARGEST_SIDE = 800


class CoverBackdrop(Gtk.Widget):
    """The square album cover in the middle, which fades to the next one."""

    def __init__(self):
        super().__init__(can_target=False)
        self._image_data: bytes | None = None
        self._picture: Gdk.Texture | None = None
        self._previous_picture: Gdk.Texture | None = None
        self._cover_change = Adw.TimedAnimation.new(
            self, 0, 1, COVER_CHANGE_MS,
            Adw.CallbackAnimationTarget.new(lambda _progress: self.queue_draw()))

    def show_cover(self, image_data: bytes, brightness: float) -> None:
        if image_data != self._image_data:
            self._image_data = image_data
            self._change_picture(create_softened_cover(image_data, brightness))

    def hide_cover(self) -> None:
        if self._image_data:
            self._image_data = None
            self._change_picture(None)

    def _change_picture(self, picture: Gdk.Texture | None) -> None:
        self._previous_picture, self._picture = self._picture, picture
        self._cover_change.play()

    def do_snapshot(self, snapshot: Gtk.Snapshot) -> None:
        if self._cover_change.get_state() is Adw.AnimationState.PLAYING:
            snapshot.push_cross_fade(self._cover_change.get_value())
            self._draw(snapshot, self._previous_picture)
            snapshot.pop()
            self._draw(snapshot, self._picture)
            snapshot.pop()
        else:
            self._draw(snapshot, self._picture)

    def _draw(self, snapshot: Gtk.Snapshot, picture: Gdk.Texture | None) -> None:
        if not picture:
            return
        width, height = self.get_width(), self.get_height()
        side = min(width * SHARE_OF_WIDTH, height * SHARE_OF_HEIGHT, LARGEST_SIDE)
        square = Graphene.Rect().init((width - side) / 2, (height - side) / 2, side, side)
        snapshot.append_scaled_texture(picture, Gsk.ScalingFilter.TRILINEAR, square)
