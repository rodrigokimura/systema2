"""CalendarScreen — the main calendar screen that orchestrates all sub-widgets."""

from __future__ import annotations

from datetime import date, timedelta

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer
from textual.screen import Screen
from textual.widgets import Footer, Header, ListView, Static

from systema2.models import Task
from systema2.repository import RepositoryError, TaskRepository
from systema2.tui.screens.calendar.constants import (
    VIEW_DAILY,
    VIEW_MONTHLY,
    VIEW_WEEKLY,
    VIEW_YEARLY,
)
from systema2.tui.screens.calendar.daily_view import DailyView
from systema2.tui.screens.calendar.monthly_view import MonthlyView
from systema2.tui.screens.calendar.sidebar import CalendarSidebar, INDEX_TO_VIEW
from systema2.tui.screens.calendar.weekly_view import WeeklyView
from systema2.tui.screens.calendar.yearly_view import YearlyView


class CalendarScreen(Screen[None]):
    """Calendar viewer with a sidebar for view-mode switching."""

    DEFAULT_CSS = """
    CalendarScreen {
        height: 1fr;
    }
    #calendar_main {
        width: 1fr;
        height: 1fr;
        padding: 1 2;
    }
    #calendar_header {
        height: auto;
        text-align: center;
        text-style: bold;
        padding-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("escape", "close", "back"),
        Binding("q", "close", "back"),
        Binding("h", "prev", "\u2190 prev"),
        Binding("l", "next", "\u2192 next"),
        Binding("j", "cursor_down", "\u2193", show=False),
        Binding("k", "cursor_up", "\u2191", show=False),
    ]

    def __init__(self, repo: TaskRepository | None = None) -> None:
        super().__init__()
        self._repo = repo
        self._today = date.today()
        self._ref = self._today
        self._view = VIEW_MONTHLY
        self._tasks_by_day: dict[date, list[Task]] = {}

    # ------------------------------------------------------------------
    # Compose
    # ------------------------------------------------------------------

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield CalendarSidebar(id="calendar_sidebar")
            with ScrollableContainer(id="calendar_main"):
                yield Static(" ", id="calendar_header")
                yield MonthlyView(
                    year=self._ref.year,
                    month=self._ref.month,
                    today=self._today,
                    tasks_by_day=self._tasks_by_day,
                    id="view_monthly",
                )
                yield WeeklyView(
                    ref=self._ref,
                    today=self._today,
                    tasks_by_day=self._tasks_by_day,
                    id="view_weekly",
                )
                yield YearlyView(
                    year=self._ref.year,
                    today=self._today,
                    tasks_by_day=self._tasks_by_day,
                    id="view_yearly",
                )
                yield DailyView(
                    ref=self._ref,
                    today=self._today,
                    tasks=self._tasks_by_day.get(self._ref, []),
                    id="view_daily",
                )
        yield Footer()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def on_mount(self) -> None:
        sidebar = self.query_one(CalendarSidebar)
        sidebar.set_active(self._view)
        lv = sidebar.query_one("#view_list", ListView)
        lv.focus()
        await self._update()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_tasks(self) -> None:
        self._tasks_by_day = {}
        if self._repo is None:
            return

        if self._view == VIEW_MONTHLY:
            start = self._ref.replace(day=1)
            nxt = start + timedelta(days=32)
            end = nxt.replace(day=1) - timedelta(days=1)
        elif self._view == VIEW_WEEKLY:
            start = self._ref - timedelta(days=self._ref.weekday())
            end = start + timedelta(days=6)
        elif self._view == VIEW_DAILY:
            start = end = self._ref
        elif self._view == VIEW_YEARLY:
            start = self._ref.replace(month=1, day=1)
            end = self._ref.replace(month=12, day=31)
        else:
            return

        try:
            all_tasks = self._repo.list_tasks()
        except RepositoryError:
            return

        for t in all_tasks:
            if t.due_date and start <= t.due_date <= end:
                self._tasks_by_day.setdefault(t.due_date, []).append(t)

        for ts in self._tasks_by_day.values():
            ts.sort(
                key=lambda t: (
                    t.completed,
                    {"H": 0, "M": 1, "L": 2}.get(t.priority.value, 1),
                    t.title,
                )
            )

    def _update_header(self) -> None:
        header = self.query_one("#calendar_header", Static)
        if self._view == VIEW_MONTHLY:
            header.update(self._ref.strftime("%B %Y"))
        elif self._view == VIEW_WEEKLY:
            monday = self._ref - timedelta(days=self._ref.weekday())
            sunday = monday + timedelta(days=6)
            header.update(
                f"Week {monday.strftime('%d %b')} \u2013 {sunday.strftime('%d %b %Y')}"
            )
        elif self._view == VIEW_YEARLY:
            header.update(str(self._ref.year))
        elif self._view == VIEW_DAILY:
            header.update(self._ref.strftime("%A %d %B %Y"))

    def _show_active_view(self) -> None:
        """Show only the widget matching the current view mode."""
        view_ids = {
            VIEW_MONTHLY: "view_monthly",
            VIEW_WEEKLY: "view_weekly",
            VIEW_YEARLY: "view_yearly",
            VIEW_DAILY: "view_daily",
        }
        for key, widget_id in view_ids.items():
            widget = self.query_one(f"#{widget_id}")
            widget.display = (key == self._view)

    async def _refresh_active_view(self) -> None:
        """Re-populate the currently active view widget with fresh data."""
        if self._view == VIEW_MONTHLY:
            await self.query_one("#view_monthly", MonthlyView).refresh_month(
                self._ref.year, self._ref.month, self._today, self._tasks_by_day,
            )
        elif self._view == VIEW_WEEKLY:
            await self.query_one("#view_weekly", WeeklyView).refresh_week(
                self._ref, self._today, self._tasks_by_day,
            )
        elif self._view == VIEW_YEARLY:
            await self.query_one("#view_yearly", YearlyView).refresh_year(
                self._ref.year, self._today, self._tasks_by_day,
            )
        elif self._view == VIEW_DAILY:
            await self.query_one("#view_daily", DailyView).refresh_day(
                self._ref, self._today, self._tasks_by_day.get(self._ref, []),
            )

    async def _update(self) -> None:
        self._load_tasks()
        self._update_header()
        self._show_active_view()
        await self._refresh_active_view()

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    async def on_list_view_selected(self, event: ListView.Selected) -> None:
        idx = event.list_view.index
        self._view = INDEX_TO_VIEW.get(idx, VIEW_MONTHLY)
        await self._update()

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def action_close(self) -> None:
        self.app.pop_screen()

    async def action_prev(self) -> None:
        if self._view == VIEW_MONTHLY:
            year = self._ref.year if self._ref.month > 1 else self._ref.year - 1
            month = self._ref.month - 1 if self._ref.month > 1 else 12
            self._ref = self._ref.replace(year=year, month=month)
        elif self._view == VIEW_WEEKLY:
            self._ref -= timedelta(weeks=1)
        elif self._view == VIEW_YEARLY:
            self._ref = self._ref.replace(year=self._ref.year - 1)
        elif self._view == VIEW_DAILY:
            self._ref -= timedelta(days=1)
        await self._update()

    async def action_next(self) -> None:
        if self._view == VIEW_MONTHLY:
            year = self._ref.year if self._ref.month < 12 else self._ref.year + 1
            month = self._ref.month + 1 if self._ref.month < 12 else 1
            self._ref = self._ref.replace(year=year, month=month)
        elif self._view == VIEW_WEEKLY:
            self._ref += timedelta(weeks=1)
        elif self._view == VIEW_YEARLY:
            self._ref = self._ref.replace(year=self._ref.year + 1)
        elif self._view == VIEW_DAILY:
            self._ref += timedelta(days=1)
        await self._update()

    def action_cursor_down(self) -> None:
        sidebar = self.query_one(CalendarSidebar)
        sidebar.query_one("#view_list", ListView).action_cursor_down()

    def action_cursor_up(self) -> None:
        sidebar = self.query_one(CalendarSidebar)
        sidebar.query_one("#view_list", ListView).action_cursor_up()
