"""DailyView widget — renders a single-day detail with full task list."""

from __future__ import annotations

from datetime import date

from rich.text import Text
from textual.widgets import Static

from systema2.models import Task
from systema2.tui.screens.calendar.constants import PRIORITY_STYLES


class TaskRow(Static):
    """A single task line inside the daily view.

    Parameters
    ----------
    task:
        The task to display.
    """

    DEFAULT_CSS = """
    TaskRow {
        height: 1;
        width: 1fr;
    }
    """

    def __init__(self, task: Task, **kwargs) -> None:
        super().__init__(**kwargs)
        self._task = task

    def render(self) -> Text:
        t = self._task
        prefix = "✓ " if t.completed else "· "
        pri = f"[{t.priority.value}]"
        text = f"  {prefix}{pri}  {t.title}"
        pri_style = PRIORITY_STYLES.get(t.priority.value, "")
        if t.completed:
            pri_style = "dim strike"
        return Text(text, style=pri_style)


class DailyView(Static):
    """Full detail view for a single day, composed of :class:`TaskRow` widgets.

    Parameters
    ----------
    ref:
        The date to display.
    today:
        Current date (used for header highlight).
    tasks:
        Tasks due on this day.
    """

    DEFAULT_CSS = """
    DailyView {
        height: auto;
        width: 1fr;
    }
    DailyView .day-title {
        height: 1;
        text-align: center;
        text-style: bold;
        width: 1fr;
        margin-bottom: 1;
    }
    DailyView .no-tasks {
        height: 1;
        width: 1fr;
        color: $text-muted;
    }
    """

    def __init__(
        self,
        ref: date | None = None,
        today: date | None = None,
        tasks: list[Task] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._ref = ref or date.today()
        self._today = today
        self._tasks = tasks or []

    def compose(self):
        header_text = self._ref.strftime("%A  %d %B %Y")
        if self._ref == self._today:
            header_text = f"[{header_text}]"
        yield Static(header_text, classes="day-title")

        if not self._tasks:
            yield Static("  No tasks due.", classes="no-tasks")
        else:
            for task in self._tasks:
                yield TaskRow(task)

    async def refresh_day(
        self,
        ref: date,
        today: date | None,
        tasks: list[Task],
    ) -> None:
        """Rebuild the view for a new day and task set."""
        self._ref = ref
        self._today = today
        self._tasks = tasks
        await self.recompose()
