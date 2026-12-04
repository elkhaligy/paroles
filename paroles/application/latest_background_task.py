from collections.abc import Callable, Iterator
from typing import Generic, TypeVar

Update = TypeVar("Update")


class LatestBackgroundTask(Generic[Update]):
    """Produces updates in the background and delivers them on the main thread.

    Only the latest task counts: starting or cancelling drops the updates of earlier ones.
    start() and cancel() are called on the main thread.
    """

    def __init__(self, run_in_background: Callable[[Callable[[], None]], None],
                 run_on_main_thread: Callable[[Callable[[], None]], None]):
        self._run_in_background = run_in_background
        self._run_on_main_thread = run_on_main_thread
        self._latest_task = 0

    def start(self, updates: Iterator[Update], on_update: Callable[[Update], None],
              after_update: Callable[[Update], None] = lambda update: None) -> None:
        """`updates` is consumed, and after_update called, in the background."""
        self._latest_task += 1
        task = self._latest_task

        def produce_updates():
            for update in updates:
                self._deliver(task, update, on_update)
                after_update(update)
                if task != self._latest_task:
                    return
        self._run_in_background(produce_updates)

    def cancel(self) -> None:
        self._latest_task += 1

    def _deliver(self, task: int, update: Update, on_update: Callable[[Update], None]) -> None:
        def deliver_if_latest():
            if task == self._latest_task:
                on_update(update)
        self._run_on_main_thread(deliver_if_latest)
