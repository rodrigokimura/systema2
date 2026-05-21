"""YearlyView widget — renders a 3×4 grid of MiniMonth widgets."""

from __future__ import annotations

from datetime import date

from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Static

from systema2.models import Task
from systema2.tui.screens.calendar.mini_month import MiniMonth


class YearlyView(Static):
    """A 3×4 grid of :class:`MiniMonth` widgets for a full year.

    Parameters
    ----------
    year:
        The year to display.
    today:
        Current date (used to highlight today in the mini months).
    tasks_by_day:
        Mapping of date → task list.
    """

    DEFAULT_CSS = """
    YearlyView {
        height: auto;
        width: 1fr;
    }
    YearlyView Grid {
        grid-size: 3;
        grid-gutter: 1 2;
        height: auto;
        width: 1fr;
    }
    """

    def __init__(
        self,
        year: int | None = None,
        today: date | None = None,
        tasks_by_day: dict[date, list[Task]] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._year = year or date.today().year
        self._today = today
        self._tasks_by_day = tasks_by_day or {}

    def compose(self) -> ComposeResult:
        grid = Grid()
        with grid:
            for month in range(1, 13):
                yield MiniMonth(
                    year=self._year,
                    month=month,
                    today=self._today,
                    tasks_by_day=self._tasks_by_day,
                )

    async def refresh_year(
        self,
        year: int,
        today: date | None,
        tasks_by_day: dict[date, list[Task]],
    ) -> None:
        """Rebuild the grid for a new year and task set."""
        self._year = year
        self._today = today
        self._tasks_by_day = tasks_by_day
        await self.recompose()
