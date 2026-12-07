"""
rfi_analysis.py  (Step 4)

Answers three questions about the Canyon View MOB RFI log (rfi_log.csv):
  1. How many days do RFIs take to get answered, by discipline and by
     who they are assigned to?
  2. Which open RFIs are past due as of the data export date (2026-10-30)?
  3. How many RFIs were submitted each month?

Judgment calls (decided by the student, per the assignment):
  * CALENDAR days, not working days. Weekends and holidays count.
    Days to answer = date_answered - date_submitted.
  * VOID RFIs (withdrawn or duplicates) are left out of EVERY measure,
    including the monthly counts. They are only shown in the status count.
  * "As of" date is the export date in README.md (2026-10-30), NOT today.
  * An open RFI is "past due" only if its due date is BEFORE 2026-10-30.
    One due ON the export date is still on time that day.

The script only READS rfi_log.csv. Everything it makes goes in outputs/.

How to run:  python rfi_analysis.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw charts straight to a file (no pop-up window needed)
import matplotlib.pyplot as plt  # matplotlib = the charting library
import pandas as pd  # pandas = the table library

# --- Settings -------------------------------------------------------------
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
AS_OF = pd.Timestamp("2026-10-30")  # data export date from README.md

OUTPUT_DIR.mkdir(exist_ok=True)

# --- Load the data --------------------------------------------------------
# parse_dates turns the date text into real dates so we can do math with them.
rfis = pd.read_csv(
    DATA_FILE, parse_dates=["date_submitted", "date_required", "date_answered"]
)

print("=" * 60)
print(f"RFI log: {len(rfis)} RFIs, as of {AS_OF.date()}")
print("=" * 60)
status_counts = rfis["status"].value_counts()
print(status_counts.to_string(), "\n")

# Leave Void RFIs out of everything below (judgment call above).
active = rfis[rfis["status"] != "Void"].copy()

# --- Question 1: days to answer -------------------------------------------
# Only CLOSED RFIs have an answer date, so only they have a "days to answer".
closed = active[active["status"] == "Closed"].copy()

# Subtracting two dates gives a time span; .dt.days turns it into a whole number.
closed["days_to_answer"] = (closed["date_answered"] - closed["date_submitted"]).dt.days

# Was the answer late? (answered after the due date)
closed["answered_late"] = closed["date_answered"] > closed["date_required"]


def summarize(group_column):
    """Build a small table of answer times grouped by one column."""
    table = (
        closed.groupby(group_column)
        .agg(
            closed_rfis=("rfi_id", "count"),
            avg_days=("days_to_answer", "mean"),
            median_days=("days_to_answer", "median"),
            max_days=("days_to_answer", "max"),
            pct_answered_late=("answered_late", "mean"),
        )
        .sort_values("avg_days", ascending=False)
    )
    table["avg_days"] = table["avg_days"].round(2)
    table["pct_answered_late"] = (table["pct_answered_late"] * 100).round(1)
    return table


by_discipline = summarize("discipline")
by_assignee = summarize("assigned_to")

overall_avg = closed["days_to_answer"].mean()
overall_median = closed["days_to_answer"].median()
overall_late = closed["answered_late"].mean() * 100

print(f"Q1. Days to answer (calendar days, {len(closed)} closed RFIs)")
print(f"    Overall average: {overall_avg:.2f} days   median: {overall_median:.0f} days")
print(f"    Answered after the due date: {overall_late:.1f}%\n")
print("    By discipline:")
print(by_discipline.to_string(), "\n")
print("    By assigned to:")
print(by_assignee.to_string(), "\n")

by_discipline.to_csv(OUTPUT_DIR / "days_to_answer_by_discipline.csv")
by_assignee.to_csv(OUTPUT_DIR / "days_to_answer_by_assignee.csv")

# --- Question 2: open RFIs past due ----------------------------------------
open_rfis = active[active["status"] == "Open"].copy()
past_due = open_rfis[open_rfis["date_required"] < AS_OF].copy()
past_due["days_past_due"] = (AS_OF - past_due["date_required"]).dt.days
past_due["days_open"] = (AS_OF - past_due["date_submitted"]).dt.days
past_due = past_due.sort_values("days_past_due", ascending=False)

past_due_cols = [
    "rfi_id", "discipline", "subject", "submitted_by", "priority", "assigned_to",
    "date_submitted", "date_required", "days_past_due", "days_open",
    "cost_impact", "schedule_impact_days",
]
print(f"Q2. Open RFIs: {len(open_rfis)}.  Past due as of {AS_OF.date()}: {len(past_due)}")
print(past_due[past_due_cols].to_string(index=False), "\n")
past_due[past_due_cols].to_csv(OUTPUT_DIR / "past_due_open_rfis.csv", index=False)

# --- Question 3: RFIs submitted each month --------------------------------
# to_period("M") turns a date like 2025-11-14 into the month 2025-11.
monthly = (
    active.groupby(active["date_submitted"].dt.to_period("M"))
    .size()
    .rename("rfis_submitted")
)
monthly.index = monthly.index.astype(str)
monthly.index.name = "month"
print("Q3. RFIs submitted per month (Void left out)")
print(monthly.to_string(), "\n")
monthly.to_csv(OUTPUT_DIR / "rfis_per_month.csv")

# --- Chart: average days to answer by discipline -----------------------------
chart_data = by_discipline["avg_days"].sort_values()  # shortest bar at the bottom
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.barh(chart_data.index, chart_data.values, color="#2f6f9f")
ax.bar_label(bars, fmt="%.1f", padding=3)  # write the number at the end of each bar
ax.axvline(overall_avg, color="#c0392b", linestyle="--", linewidth=1)
ax.text(overall_avg + 0.1, -0.6, f"project avg {overall_avg:.1f}", color="#c0392b", fontsize=9)
ax.set_xlabel("Average calendar days from submitted to answered")
ax.set_title("Canyon View MOB: average days to answer an RFI, by discipline\n"
             f"(closed RFIs only, n={len(closed)}, Void excluded)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "avg_days_by_discipline.png", dpi=150)
plt.close(fig)

# Monthly chart (a bonus, used in REPORT.md)
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(monthly.index, monthly.values, color="#7f8c8d")
ax.set_ylabel("RFIs submitted")
ax.set_title("RFIs submitted per month (Void excluded)")
ax.tick_params(axis="x", rotation=45)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "rfis_per_month.png", dpi=150)
plt.close(fig)

print(f"Saved tables and charts to {OUTPUT_DIR}/")

# --- Hand-check helper ---------------------------------------------------------
structural = closed[closed["discipline"] == "Structural"]
print("\nHand check (Structural): "
      f"{len(structural)} closed RFIs, total {structural['days_to_answer'].sum()} days, "
      f"average {structural['days_to_answer'].mean():.2f} days")
print('  Excel: in M2 =IF(I2="","",I2-B2), fill down, then '
      '=AVERAGEIFS(M:M,C:C,"Structural",J:J,"Closed")')
