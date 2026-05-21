"""DayCell widget — a single day cell used in monthly and weekly grids."""

from __future__ import annotations

from datetime import date

from rich.text import Text
from textual.widgets import Static

from systema2.models import Task
from systema2.tui.screens.calendar.constants import PRIORITY_STYLES


class DayCell(Static):
    """Renders a single day cell with the day number and task summaries.

    Parameters
    ----------
    day_date:
        The date this cell represents, or ``None`` for an empty cell.
    tasks:
        Tasks due on this day.
    is_today:
        Whether this day is the current date.
    cell_height:
        Number of rows the cell occupies (including the day-number row).
    """

    DEFAULT_CSS = """
    DayCell {
        height: auto;
        width: 1fr;
    }
    """

    def __init__(
        self,
        day_date: date | None = None,
        tasks: list[Task] | None = None,
        is_today: bool = False,
        cell_height: int = 4,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.day_date = day_date
        self.tasks = tasks or []
        self.is_today = is_today
        self.cell_height = cell_height

    def render(self) -> Text:
        result = Text()
        if self.day_date is None:
            return result

        max_tasks = self.cell_height - 2
        day = self.day_date.day

        # Day number
        mark = f" {day}"
        style = "bold yellow on magenta" if self.is_today else "bold"
        result.append(mark, style=style)
        result.append("\n")

        # Task lines
        for i in range(max_tasks):
            if i < len(self.tasks):
                t = self.tasks[i]
                prefix = "✓ " if t.completed else "· "
                text = prefix + t.title
                pri_style = PRIORITY_STYLES.get(t.priority.value, "")
                if t.completed:
                    pri_style = "dim strike"
                result.append(f" {text}\n", style=pri_style)
            elif i == max_tasks - 1 and len(self.tasks) > max_tasks:
                overflow = len(self.tasks) - max_tasks
                result.append(f" +{overflow} more\n", style="dim")

        return result

    def update_day(
        self,
        day_date: date | None,
        tasks: list[Task] | None = None,
        is_today: bool = False,
    ) -> None:
        """Update the cell data and refresh."""
        self.day_date = day_date
        self.tasks = tasks or []
        self.is_today = is_today
        self.refresh()
