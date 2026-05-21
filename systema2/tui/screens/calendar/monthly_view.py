"""MonthlyView widget — renders a full month grid with DayCell widgets."""

from __future__ import annotations

import calendar as cal_mod
from datetime import date

from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Static

from systema2.models import Task
from systema2.tui.screens.calendar.day_cell import DayCell


class MonthlyView(Static):
    """A monthly calendar grid composed of individual :class:`DayCell` widgets.

    Parameters
    ----------
    year, month:
        The month to display.
    today:
        Current date (used to highlight today's cell).
    tasks_by_day:
        Mapping of date → task list.
    cell_height:
        Row height per day cell.
    """

    DEFAULT_CSS = """
    MonthlyView {
        height: auto;
        width: 1fr;
    }
    MonthlyView Grid {
        grid-size: 7;
        grid-gutter: 0;
        height: auto;
        width: 1fr;
    }
    MonthlyView .day-header {
        height: 1;
        text-align: center;
        text-style: bold;
        width: 1fr;
    }
    """

    def __init__(
        self,
        year: int | None = None,
        month: int | None = None,
        today: date | None = None,
        tasks_by_day: dict[date, list[Task]] | None = None,
        cell_height: int = 4,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        _today = today or date.today()
        self._year = year or _today.year
        self._month = month or _today.month
        self._today = today
        self._tasks_by_day = tasks_by_day or {}
        self._cell_height = cell_height

    def compose(self) -> ComposeResult:
        grid = Grid()
        with grid:
            # Day name headers
            for name in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"):
                yield Static(name, classes="day-header")
            # Weeks
            calendar = cal_mod.Calendar(firstweekday=cal_mod.MONDAY)
            weeks = calendar.monthdayscalendar(self._year, self._month)
            for week in weeks:
                for day in week:
                    if day == 0:
                        yield DayCell(
                            day_date=None,
                            cell_height=self._cell_height,
                            classes="empty-day",
                        )
                    else:
                        d = date(self._year, self._month, day)
                        yield DayCell(
                            day_date=d,
                            tasks=self._tasks_by_day.get(d, []),
                            is_today=(self._today == d),
                            cell_height=self._cell_height,
                        )

    async def refresh_month(
        self,
        year: int,
        month: int,
        today: date | None,
        tasks_by_day: dict[date, list[Task]],
    ) -> None:
        """Rebuild the grid for a new month and task set."""
        self._year = year
        self._month = month
        self._today = today
        self._tasks_by_day = tasks_by_day
        await self.recompose()
