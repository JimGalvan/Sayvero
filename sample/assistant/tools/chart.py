"""Chart rendering from structured data — no code execution involved.

A fixed-purpose tool rather than a sandbox: the model supplies a title and two
parallel lists, never code, so there is no execution surface to secure. Output
is pinned to outputs/ and the filename is stripped of directory components, so
a crafted name can't write elsewhere on disk.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

# Headless backend — selected before pyplot is imported.
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from langchain_core.tools import tool  # noqa: E402

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"


def _safe_target(filename: str) -> Path | str:
    """Resolve ``filename`` inside OUTPUTS_DIR, or return an error string."""
    name = Path(filename).name
    if not name:
        return "Error: filename must not be empty."
    if not name.lower().endswith(".png"):
        name += ".png"
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUTS_DIR / name


def _validate(labels: list[str], values: list[float]) -> str | None:
    if len(labels) != len(values):
        return "Error: labels and values must be the same length."
    if not labels:
        return "Error: nothing to plot."
    if any(v < 0 for v in values):
        return "Error: values must not be negative."
    return None


@tool
def render_pie_chart(title: str, labels: list[str], values: list[float], filename: str) -> str:
    """Render a labeled pie chart and save it as a PNG under outputs/.

    Args:
        title: Chart title.
        labels: One label per slice, e.g. product categories.
        values: One non-negative number per label, same length as labels.
        filename: Output name, e.g. "revenue_by_category.png". Directory
            components are stripped — the file always lands in outputs/.
    """
    if error := _validate(labels, values):
        return error
    target = _safe_target(filename)
    if isinstance(target, str):
        return target

    fig, ax = plt.subplots()
    ax.pie(values, labels=labels, autopct="%1.0f%%")
    ax.set_title(title)
    try:
        fig.savefig(target, dpi=100, bbox_inches="tight")
    finally:
        plt.close(fig)
    return f"Saved to outputs/{target.name}"


@tool
def render_bar_chart(
    title: str, labels: list[str], values: list[float], filename: str, ylabel: str = ""
) -> str:
    """Render a labeled bar chart and save it as a PNG under outputs/.

    Prefer this over a pie chart when comparing more than about five
    categories, or when the values aren't parts of a whole.

    Args:
        title: Chart title.
        labels: One label per bar.
        values: One non-negative number per label, same length as labels.
        filename: Output name, e.g. "revenue_by_month.png".
        ylabel: Optional y-axis label, e.g. "Revenue (USD)".
    """
    if error := _validate(labels, values):
        return error
    target = _safe_target(filename)
    if isinstance(target, str):
        return target

    fig, ax = plt.subplots(figsize=(max(6, len(labels) * 0.9), 4.5))
    ax.bar(labels, values, color="#2f6feb")
    ax.set_title(title)
    if ylabel:
        ax.set_ylabel(ylabel)
    fig.autofmt_xdate(rotation=30)
    try:
        fig.savefig(target, dpi=100, bbox_inches="tight")
    finally:
        plt.close(fig)
    return f"Saved to outputs/{target.name}"
