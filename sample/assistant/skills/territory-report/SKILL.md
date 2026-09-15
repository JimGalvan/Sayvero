---
name: territory-report
description: "Produce a territory report: revenue broken down by category, product, or customer, with a chart and a written summary saved to outputs/. Use when asked how the territory is performing, what a customer spent, or for any revenue breakdown."
---

# Territory Report

## 1. Agree the scope

Confirm what's being asked for before querying: which breakdown (category,
product, customer, or period), and over what date range. If it's ambiguous,
pick the most useful reading, state your assumption, and carry on.

## 2. Pull the numbers

Ask **analyst** for the breakdown. Have it aggregate in SQL and return totals,
not raw rows. Unless told otherwise, count only orders with status `paid` —
pending orders aren't revenue yet. Say which you used.

## 3. Chart it

Call `render_bar_chart` for most breakdowns; use `render_pie_chart` only for
shares of a whole across five or fewer categories. Save into `/outputs/`.

## 4. Write it up

- Lead with the headline number, then the breakdown, then one or two things
  worth noticing — a concentration, an outlier, a gap.
- Be factual. If a figure looks surprising, say so rather than smoothing it out.
- Convert to HTML with `markdown_to_html` and save to
  `/outputs/territory-report-YYYY-MM-DD.html`.

## Done

Tell Alex where the report and chart landed, and give the headline figure in
your reply so they don't have to open the file to get it.
