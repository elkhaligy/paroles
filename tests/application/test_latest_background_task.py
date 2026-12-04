import unittest

from paroles.application.latest_background_task import LatestBackgroundTask


class LatestBackgroundTaskTests(unittest.TestCase):
    def setUp(self):
        self.main_thread_tasks = []
        self.received = []
        self.task = LatestBackgroundTask(run_in_background=lambda task: task(),
                                         run_on_main_thread=self.main_thread_tasks.append)

    def run_main_thread(self):
        for task in self.main_thread_tasks:
            task()

    def test_updates_arrive_on_the_main_thread(self):
        self.task.start(iter([1, 2]), self.received.append)
        self.assertEqual(self.received, [])
        self.run_main_thread()
        self.assertEqual(self.received, [1, 2])

    def test_only_the_latest_task_delivers(self):
        self.task.start(iter(["earlier"]), self.received.append)
        self.task.start(iter(["latest"]), self.received.append)
        self.run_main_thread()
        self.assertEqual(self.received, ["latest"])

    def test_cancelled_task_stops_working(self):
        updates = iter([1, 2, 3])
        self.task.start(updates, self.received.append, after_update=lambda _: self.task.cancel())
        self.run_main_thread()
        self.assertEqual(self.received, [])
        self.assertEqual(list(updates), [2, 3])
