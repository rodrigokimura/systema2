"""Shared constants for the calendar module."""

# Sidebar view keys
VIEW_MONTHLY = "monthly"
VIEW_WEEKLY = "weekly"
VIEW_YEARLY = "yearly"
VIEW_DAILY = "daily"

# Box-drawing characters for grid borders
BOX = {
    "tl": "┌",
    "tm": "┬",
    "tr": "┐",
    "ml": "├",
    "mm": "┼",
    "mr": "┤",
    "bl": "└",
    "bm": "┴",
    "br": "┘",
    "v": "│",
}

# Priority → Rich style mapping
PRIORITY_STYLES: dict[str, str] = {
    "H": "bold red",
    "M": "bold yellow",
    "L": "dim",
}
