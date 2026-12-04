import unittest

from paroles.application.background_lyrics_loader import BackgroundLyricsLoader
from paroles.application.latest_background_task import LatestBackgroundTask
from paroles.application.loading_update import LoadingStep, LoadingUpdate
from paroles.domain.track import Track

TRACK = Track("id", "Un", "Moi")


class FakeLoader:
    def __init__(self):
        self.went_online = False

    def load(self, track):
        yield LoadingUpdate(LoadingStep.SEARCHING)
        self.went_online = True
        yield LoadingUpdate(LoadingStep.NOT_FOUND)


class BackgroundLyricsLoaderTests(unittest.TestCase):
    def setUp(self):
        self.loader = FakeLoader()
        self.main_thread_tasks = []
        self.steps = []
        self.while_waiting = lambda: None
        self.background_loader = BackgroundLyricsLoader(
            self.loader,
            LatestBackgroundTask(run_in_background=lambda task: task(),
                                 run_on_main_thread=self.main_thread_tasks.append),
            wait_before_searching=lambda: self.while_waiting())

    def start(self):
        self.background_loader.start(TRACK, lambda update: self.steps.append(update.step))

    def run_main_thread(self):
        for task in self.main_thread_tasks:
            task()

    def test_updates_arrive_in_order_on_the_main_thread(self):
        self.start()
        self.assertEqual(self.steps, [])
        self.run_main_thread()
        self.assertEqual(self.steps, [LoadingStep.SEARCHING, LoadingStep.NOT_FOUND])

    def test_updates_for_an_earlier_track_are_dropped(self):
        self.start()
        self.background_loader.cancel()
        self.run_main_thread()
        self.assertEqual(self.steps, [])

    def test_skipped_song_never_goes_online(self):
        self.while_waiting = self.background_loader.cancel
        self.start()
        self.assertFalse(self.loader.went_online)
