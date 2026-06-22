from abc import ABC, abstractmethod
from typing import Any

class ResumableIterator(ABC):
    """Base class for iterators that can pause and resume"""

    @abstractmethod
    def __iter__(self):
        """Return the iterator object"""
        return self

    @abstractmethod
    def __next__(self):
        """Return the next item or stop if finished"""
        pass

    @abstractmethod
    def get_state(self) -> dict[str, Any]:
        """
        Save the current spot.
        Returns a dictionary representing the current position.
        """
        pass

    @abstractmethod
    def set_state(self, state: dict[str, Any]) -> None:
        """
        Go back to a saved spot.
        Args:
            state: The dictionary you got from get_state()
        """
        pass

class ResumableListIterator(ResumableIterator):
    def __init__(self, items: list):
        self.items = items
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.items):
            raise StopIteration

        result = self.items[self.index]
        self.index += 1
        return result

    def get_state(self) -> dict[str, Any]:
        """Return where we are"""
        return {
            'index': self.index,
            'total_items': len(self.items)
        }

    def set_state(self, state: dict[str, Any]) -> None:
        """Go back to the saved position"""
        self.index = state['index']
        # Optional: check if the list size matches
        if state.get('total_items') != len(self.items):
            raise ValueError("State was saved for different data")
        


class Resumable2DIterator(ResumableIterator):
    def __init__(self, items: list[list]):
        self.items = items
        self.outer_index = 0
        self.inner_index = 0

    def __iter__(self):
        return self

    def __next__(self):
        # We might need to skip empty lists
        while self.outer_index < len(self.items):
            current_list = self.items[self.outer_index]

            # If this list is empty, go to the next one
            if len(current_list) == 0:
                self.outer_index += 1
                self.inner_index = 0
                continue

            # If we finished this list, go to the next one
            if self.inner_index >= len(current_list):
                self.outer_index += 1
                self.inner_index = 0
                continue

            # Return the item and move forward
            result = current_list[self.inner_index]
            self.inner_index += 1
            return result

        # Everything is finished
        raise StopIteration

    def get_state(self) -> dict[str, Any]:
        return {
            'outer_index': self.outer_index,
            'inner_index': self.inner_index
        }

    def set_state(self, state: dict[str, Any]) -> None:
        self.outer_index = state['outer_index']
        self.inner_index = state['inner_index']


class Resumable3DIterator(ResumableIterator):
    def __init__(self, items: list[list[list[Any]]]):
        self.items = items
        self.outer_index = 0
        self.middle_index = 0
        self.inner_index = 0

    def __iter__(self):
        return self

    def __next__(self) -> Any:
        while self.outer_index < len(self.items):
            current_list = self.items[self.outer_index]

            if self.middle_index >= len(current_list):
                self.outer_index += 1
                self.middle_index = 0
                self.inner_index = 0
                continue

            inner_list = current_list[self.middle_index]

            if self.inner_index >= len(inner_list):
                self.middle_index += 1
                self.inner_index = 0
                continue

            result = inner_list[self.inner_index]
            self.inner_index += 1
            return result

        raise StopIteration

    def get_state(self) -> dict[str, Any]:
        return {
            "outer_index": self.outer_index,
            "middle_index": self.middle_index,
            "inner_index": self.inner_index,
        }

    def set_state(self, state: dict[str, Any]) -> None:
        try:
            self.outer_index = state["outer_index"]
            self.middle_index = state["middle_index"]
            self.inner_index = state["inner_index"]
        except KeyError:
            raise ValueError("Invalid state")