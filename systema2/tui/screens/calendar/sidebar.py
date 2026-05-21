"""CalendarSidebar widget — view-mode selector for the calendar."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label, ListItem, ListView

from systema2.tui.screens.calendar.constants import (
    VIEW_DAILY,
    VIEW_MONTHLY,
    VIEW_WEEKLY,
    VIEW_YEARLY,
)

# Ordered list of view modes (index ↔ sidebar position)
VIEW_OPTIONS: list[tuple[str, str]] = [
    (VIEW_MONTHLY, "Monthly"),
    (VIEW_WEEKLY, "Weekly"),
    (VIEW_YEARLY, "Yearly"),
    (VIEW_DAILY, "Daily"),
]

INDEX_TO_VIEW = {i: key for i, (key, _) in enumerate(VIEW_OPTIONS)}
VIEW_TO_INDEX = {key: i for i, (key, _) in enumerate(VIEW_OPTIONS)}


class CalendarSidebar(Vertical):
    """Sidebar with a :class:`ListView` for switching calendar views.

    The parent screen should listen for ``ListView.Selected`` events
    and read ``.index`` to determine the chosen view mode.
    """

    DEFAULT_CSS = """
    CalendarSidebar {
        width: 18;
        border-right: solid $accent;
        background: $surface;
    }
    CalendarSidebar ListView {
        height: auto;
    }
    CalendarSidebar .section {
        text-style: bold;
        width: 100%;
        content-align: center middle;
        padding-top: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield Label("Views", classes="section")
        yield ListView(
            *(ListItem(Label(label)) for _, label in VIEW_OPTIONS),
            id="view_list",
        )

    def set_active(self, view: str) -> None:
        """Highlight the sidebar entry for *view*."""
        lv = self.query_one("#view_list", ListView)
        lv.index = VIEW_TO_INDEX.get(view, 0)
