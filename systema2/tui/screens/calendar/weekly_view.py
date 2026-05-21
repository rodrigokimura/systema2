"""WeeklyView widget — renders a 7-day week grid with DayCell widgets."""

from __future__ import annotations

from datetime import date, timedelta

from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Static

from systema2.models import Task
from systema2.tui.screens.calendar.day_cell import DayCell


class WeeklyView(Static):
    """A weekly calendar grid composed of individual :class:`DayCell` widgets.

    Parameters
    ----------
    ref:
        Any date within the target week (Monday is derived).
    today:
        Current date (used to highlight today's cell).
    tasks_by_day:
        Mapping of date → task list.
    cell_height:
        Row height per day cell.
    """

    DEFAULT_CSS = """
    WeeklyView {
        height: auto;
        width: 1fr;
    }
    WeeklyView Grid {
        grid-size: 7;
        grid-gutter: 0;
        height: auto;
        width: 1fr;
    }
    WeeklyView .day-header {
        height: 1;
        text-align: center;
        text-style: bold;
        width: 1fr;
    }
    """

    def __init__(
        self,
        ref: date | None = None,
        today: date | None = None,
        tasks_by_day: dict[date, list[Task]] | None = None,
        cell_height: int = 6,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._ref = ref or date.today()
        self._today = today
        self._tasks_by_day = tasks_by_day or {}
        self._cell_height = cell_height

    def compose(self) -> ComposeResult:
        monday = self._ref - timedelta(days=self._ref.weekday())
        grid = Grid()
        with grid:
            for name in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"):
                yield Static(name, classes="day-header")
            for i in range(7):
                d = monday + timedelta(days=i)
                yield DayCell(
                    day_date=d,
                    tasks=self._tasks_by_day.get(d, []),
                    is_today=(self._today == d),
                    cell_height=self._cell_height,
                )

    async def refresh_week(
        self,
        ref: date,
        today: date | None,
        tasks_by_day: dict[date, list[Task]],
    ) -> None:
        """Rebuild the grid for a new week and task set."""
        self._ref = ref
        self._today = today
        self._tasks_by_day = tasks_by_day
        await self.recompose()
