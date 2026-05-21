"""MiniMonth widget — a compact single-month block for the yearly view."""

from __future__ import annotations

import calendar as cal_mod
from datetime import date

from rich.text import Text
from textual.widgets import Static

from systema2.models import Task


class MiniMonth(Static):
    """Renders a compact mini-month with task indicators.

    Parameters
    ----------
    year, month:
        The month to display.
    today:
        Current date (used for bracket highlight).
    tasks_by_day:
        Mapping of date → task list (days with tasks get a ``*`` marker).
    """

    DEFAULT_CSS = """
    MiniMonth {
        height: auto;
        width: 1fr;
        min-width: 22;
    }
    """

    def __init__(
        self,
        year: int,
        month: int,
        today: date | None = None,
        tasks_by_day: dict[date, list[Task]] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._year = year
        self._month = month
        self._today = today
        self._tasks_by_day = tasks_by_day or {}

    def render(self) -> Text:
        calendar = cal_mod.Calendar(firstweekday=cal_mod.MONDAY)
        result = Text()

        # Month name
        result.append(f" {cal_mod.month_name[self._month][:3]}\n", style="bold cyan")

        # Day labels
        result.append(" Mo Tu We Th Fr Sa Su\n")

        # Weeks
        for week in calendar.monthdayscalendar(self._year, self._month):
            cells: list[str] = []
            for day in week:
                if day == 0:
                    cells.append("  ")
                else:
                    mark = f"{day:2d}"
                    d = date(self._year, self._month, day)
                    if self._today and self._today == d:
                        mark = f"[{mark}]"
                    elif d in self._tasks_by_day:
                        mark = f"*{mark.lstrip()}"
                    cells.append(mark)
            result.append(" " + " ".join(cells) + "\n")

        return result

    def update_month(
        self,
        year: int,
        month: int,
        today: date | None,
        tasks_by_day: dict[date, list[Task]],
    ) -> None:
        """Update the month data and refresh."""
        self._year = year
        self._month = month
        self._today = today
        self._tasks_by_day = tasks_by_day
        self.refresh()
