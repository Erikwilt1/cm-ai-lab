"""
oac_past_due_list.py  (Step 5: my own question)

QUESTION: Which RFIs should we push on at this week's OAC meeting
(Owner-Architect-Contractor), and whose court is the ball in?

Why it matters: an unanswered RFI is a crew that cannot finish an area.
On this job the open RFIs are mostly MEP, and MEP rough-in is what gets
covered up by drywall and ceilings. The PM needs a one-page list, oldest
first, that names who owes each answer.

What this script makes (in outputs/):
  * OAC_Past_Due_RFIs.xlsx  - an Excel workbook to hand out at the meeting
        Sheet "Past Due"        : open RFIs past due, oldest first
        Sheet "Due Next 7 Days" : open RFIs not late yet but due within a week
        Sheet "Ball in Court"   : count of past-due RFIs and days late, by who owes the answer
        Sheet "Notes"           : as-of date and the rules used
  * past_due_by_assignee.png - chart of past-due RFIs by who owes the answer

Rules (same as rfi_analysis.py): calendar days, Void RFIs left out,
as-of date 2026-10-30 from README.md, "past due" = due date BEFORE 2026-10-30.

How to run:  python oac_past_due_list.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts to a file, no window
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
AS_OF = pd.Timestamp("2026-10-30")
LOOK_AHEAD_DAYS = 7  # "due next week" window for the second sheet

OUTPUT_DIR.mkdir(exist_ok=True)

# --- Load and filter ------------------------------------------------------
rfis = pd.read_csv(
    DATA_FILE, parse_dates=["date_submitted", "date_required", "date_answered"]
)
open_rfis = rfis[rfis["status"] == "Open"].copy()  # Open already excludes Void and Closed

# Days math (calendar days)
open_rfis["days_open"] = (AS_OF - open_rfis["date_submitted"]).dt.days
open_rfis["days_past_due"] = (AS_OF - open_rfis["date_required"]).dt.days

past_due = open_rfis[open_rfis["date_required"] < AS_OF]
# "Oldest first" = the one that has been late the longest goes on top.
past_due = past_due.sort_values(["days_past_due", "rfi_id"], ascending=[False, True])

due_soon = open_rfis[
    (open_rfis["date_required"] >= AS_OF)
    & (open_rfis["date_required"] <= AS_OF + pd.Timedelta(days=LOOK_AHEAD_DAYS))
].sort_values("date_required")
# For the "due soon" sheet, show days LEFT instead of a negative "days past due"
due_soon = due_soon.assign(days_until_due=(due_soon["date_required"] - AS_OF).dt.days)

# --- Ball-in-court summary --------------------------------------------------
ball_in_court = (
    past_due.groupby("assigned_to")
    .agg(
        past_due_rfis=("rfi_id", "count"),
        oldest_days_past_due=("days_past_due", "max"),
        avg_days_past_due=("days_past_due", "mean"),
        with_cost_impact_yes_or_tbd=("cost_impact", lambda s: s.isin(["Yes", "TBD"]).sum()),
    )
    .sort_values("past_due_rfis", ascending=False)
    .reset_index()
)
ball_in_court["avg_days_past_due"] = ball_in_court["avg_days_past_due"].round(1)

# Groups of the SAME question asked room by room (one answer could close several)
past_due_topic = past_due["subject"].str.replace(r"\s+in\s+(Room|Exam)\s+\d+$", "", regex=True)
repeat_topics = past_due_topic.value_counts()
repeat_topics = repeat_topics[repeat_topics > 1]

# --- Print the key numbers ---------------------------------------------------
print(f"As of {AS_OF.date()}: {len(open_rfis)} open RFIs")
print(f"  Past due:            {len(past_due)}")
print(f"  Due in next {LOOK_AHEAD_DAYS} days:   {len(due_soon)}")
print(f"  Not due for a while: {len(open_rfis) - len(past_due) - len(due_soon)}\n")
print("Ball in court (past due only):")
print(ball_in_court.to_string(index=False), "\n")
print("Same question asked more than once on the past-due list:")
print(repeat_topics.to_string(), "\n")

# --- Build the Excel workbook ------------------------------------------------
meeting_cols = {
    "rfi_id": "RFI",
    "assigned_to": "Ball in court",
    "discipline": "Discipline",
    "subject": "Subject",
    "submitted_by": "Submitted by",
    "priority": "Priority",
    "date_submitted": "Submitted",
    "date_required": "Due",
    "days_past_due": "Days past due",
    "days_open": "Days open",
    "cost_impact": "Cost impact",
}
past_due_sheet = past_due[list(meeting_cols)].rename(columns=meeting_cols)
past_due_sheet.insert(len(past_due_sheet.columns), "Action / notes from OAC", "")

soon_cols = {k: v for k, v in meeting_cols.items() if k != "days_past_due"}
due_soon_sheet = due_soon[list(soon_cols) + ["days_until_due"]].rename(
    columns={**soon_cols, "days_until_due": "Days until due"}
)

notes = pd.DataFrame(
    {
        "Item": [
            "Project", "As-of date", "Days", "Void RFIs", "Past due means",
            "Sort order", "Source file", "How to check one row",
        ],
        "Value": [
            "Canyon View Medical Office Building (synthetic data)",
            "2026-10-30 (data export date, README.md)",
            "Calendar days",
            "Left out",
            "Status = Open and Due date is before 2026-10-30",
            "Oldest first: most days past due at the top",
            "rfi_log.csv (read only, never edited)",
            "Days past due = DATE(2026,10,30) - Due date. For RFI-079: 10/30/2026 - 4/2/2026 = 211",
        ],
    }
)

xlsx_path = OUTPUT_DIR / "OAC_Past_Due_RFIs.xlsx"
with pd.ExcelWriter(xlsx_path, engine="openpyxl", date_format="mm/dd/yyyy",
                    datetime_format="mm/dd/yyyy") as writer:
    past_due_sheet.to_excel(writer, sheet_name="Past Due", index=False, startrow=2)
    due_soon_sheet.to_excel(writer, sheet_name="Due Next 7 Days", index=False, startrow=2)
    ball_in_court.rename(columns={
        "assigned_to": "Ball in court",
        "past_due_rfis": "Past-due RFIs",
        "oldest_days_past_due": "Oldest (days past due)",
        "avg_days_past_due": "Average days past due",
        "with_cost_impact_yes_or_tbd": "Cost impact Yes or TBD",
    }).to_excel(writer, sheet_name="Ball in Court", index=False, startrow=2)
    notes.to_excel(writer, sheet_name="Notes", index=False, startrow=2)

    # Make it look like something you would actually hand out
    titles = {
        "Past Due": f"Canyon View MOB - Past-due RFIs for OAC meeting (as of 10/30/2026) - {len(past_due)} RFIs",
        "Due Next 7 Days": f"Canyon View MOB - Open RFIs due by {(AS_OF + pd.Timedelta(days=LOOK_AHEAD_DAYS)):%m/%d/%Y}",
        "Ball in Court": "Canyon View MOB - Who owes the past-due answers",
        "Notes": "How this list was made",
    }
    header_fill = PatternFill("solid", fgColor="1F4E78")
    for name, ws in writer.sheets.items():
        ws["A1"] = titles[name]
        ws["A1"].font = Font(bold=True, size=13)
        for cell in ws[3]:  # header row (row 3, because we started at startrow=2)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = header_fill
            cell.alignment = Alignment(wrap_text=True, vertical="center")
        # Set column widths from the longest value in each column
        for col_cells in ws.iter_cols(min_row=3):
            longest = max(len(str(c.value)) if c.value is not None else 0 for c in col_cells)
            ws.column_dimensions[get_column_letter(col_cells[0].column)].width = min(max(longest + 2, 10), 60)
        ws.freeze_panes = "A4"  # keep the header visible while scrolling
    ws = writer.sheets["Past Due"]
    ws.column_dimensions[get_column_letter(ws.max_column)].width = 35  # room for notes
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True

print(f"Saved {xlsx_path}")

# --- Chart: past-due RFIs by who owes the answer --------------------------------
fig, ax = plt.subplots(figsize=(9, 4.8))
colors = {"MEP Engineer": "#c0392b"}
for i, row in enumerate(past_due.itertuples()):
    ax.barh(i, row.days_past_due, color=colors.get(row.assigned_to, "#7f8c8d"))
    ax.text(row.days_past_due + 2, i, f"{row.days_past_due}", va="center", fontsize=8)
ax.set_yticks(range(len(past_due)))
ax.set_yticklabels([f"{r.rfi_id}  {r.subject[:38]}" for r in past_due.itertuples()], fontsize=8)
ax.invert_yaxis()  # oldest on top, same as the Excel list
ax.set_xlabel("Calendar days past due (as of 10/30/2026)")
mep = (past_due["assigned_to"] == "MEP Engineer").sum()
ax.set_title(f"Past-due RFIs, oldest first: {mep} of {len(past_due)} are with the MEP Engineer (red)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "past_due_by_assignee.png", dpi=150)
plt.close(fig)
print(f"Saved {OUTPUT_DIR / 'past_due_by_assignee.png'}")
