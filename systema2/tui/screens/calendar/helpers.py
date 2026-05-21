"""Shared helper functions for calendar grid drawing."""

from __future__ import annotations


def box_line(left: str, mid: str, right: str, col_width: int, n_cols: int = 7) -> str:
    """Build a horizontal box-drawing border line."""
    cell = "─" * col_width
    return left + mid.join([cell] * n_cols) + right
