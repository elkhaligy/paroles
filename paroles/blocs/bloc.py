from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Generic, TypeVar

Event = TypeVar("Event")
State = TypeVar("State")


class Bloc(ABC, Generic[Event, State]):
    """Events in, states out. Used only on the main thread.

    A state describes everything its component shows, so it never depends on earlier states.
    """

    def __init__(self, initial_state: State):
        self._state = initial_state
        self._listeners: list[Callable[[State], None]] = []

    @property
    def state(self) -> State:
        return self._state

    def add(self, event: Event) -> None:
        self._handle_event(event)

    def subscribe(self, on_state_changed: Callable[[State], None]) -> None:
        """Call on_state_changed now with the current state, then after each change."""
        self._listeners.append(on_state_changed)
        on_state_changed(self._state)

    @abstractmethod
    def _handle_event(self, event: Event) -> None:
        """React to one event, usually by emitting a new state."""

    def _emit(self, state: State) -> None:
        if state == self._state:
            return
        self._state = state
        for on_state_changed in self._listeners:
            on_state_changed(state)
