# Canyon View MOB: RFI Log Analysis

*Data: `rfi_log.csv` (synthetic), 250 RFIs. As-of date: **October 30, 2026** (the export date in README.md).*

## How the numbers were made

| Judgment call | Choice | Why |
|---|---|---|
| Calendar or working days | **Calendar days** | The README defines durations as calendar days, and the due dates (3 / 7 / 10 days) are calendar days too. |
| Void RFIs (withdrawn or duplicate) | **Left out of every measure** | A withdrawn or duplicate RFI never needed an answer, so it would distort answer times and monthly counts. |
| "Days to answer" | `date_answered - date_submitted` | Closed RFIs only; open RFIs have no answer date yet. |
| "Past due" | Open, with `date_required` **before** 2026-10-30 | An RFI due on the export date itself is still on time that day. |

Scripts: `check_duplicates.py` (Step 3 warm-up) and `rfi_analysis.py` (this report). Tables are in `outputs/`.

## Status of the log

| Status | RFIs |
|---|---|
| Closed | 221 |
| Open | 17 |
| Void | 12 |
| **Total** | **250** |

## 1. How long do RFIs take to get answered?

The 221 closed RFIs took an average of **8.4 calendar days** (median 6). More than half (**53%**) were answered after their due date.

![Average days to answer by discipline](outputs/avg_days_by_discipline.png)

| Discipline | Closed RFIs | Avg days | Median | Longest | % answered late |
|---|---|---|---|---|---|
| Fire Protection | 19 | 11.26 | 9 | 26 | 68% |
| Mechanical | 37 | 10.73 | 10 | 25 | 73% |
| Electrical | 29 | 9.62 | 8 | 27 | 76% |
| Plumbing | 12 | 9.42 | 9.5 | 17 | 58% |
| Architectural | 68 | 7.84 | 5 | 42 | 43% |
| Civil | 21 | 6.62 | 5 | 22 | 29% |
| Structural | 35 | **5.17** | 4 | 11 | 40% |

| Assigned to | Closed RFIs | Avg days | Median | Longest | % answered late |
|---|---|---|---|---|---|
| Owner | 8 | 17.25 | 11 | 42 | 88% |
| MEP Engineer | 93 | 10.24 | 9 | 26 | 71% |
| Architect | 66 | 7.02 | 5 | 32 | 41% |
| Civil Engineer | 21 | 6.62 | 5 | 22 | 29% |
| Structural Engineer | 33 | 4.97 | 4 | 11 | 36% |

**What it means:** the MEP trades (fire protection, mechanical, electrical, plumbing) wait about twice as long as structural, and the MEP Engineer carries the biggest load (93 answered RFIs) at about 10 days each. The Owner gets few RFIs but is the slowest to answer (17 days on average). Structural is fast and steady.

> Small note: there are 35 Structural-*discipline* RFIs but only 33 assigned to the Structural Engineer, so the two tables slice the log differently on purpose.

## 2. Which open RFIs are past due?

Of 17 open RFIs, **13 are past due** as of October 30, 2026. **12 of the 13 sit with the MEP Engineer.** The oldest (RFI-079, a missing light fixture type) is 211 days past due. Full list: `outputs/past_due_open_rfis.csv`.

| RFI | Discipline | Subject | Assigned to | Due | Days past due |
|---|---|---|---|---|---|
| RFI-079 | Electrical | Light fixture type missing in Room 213 | MEP Engineer | 2026-04-02 | 211 |
| RFI-093 | Mechanical | RTU-2 curb dimension mismatch | MEP Engineer | 2026-04-23 | 190 |
| RFI-124 | Fire Protection | Fire riser room clearance | MEP Engineer | 2026-05-20 | 163 |
| RFI-122 | Mechanical | Smoke damper access at corridor Level 2 | MEP Engineer | 2026-05-22 | 161 |
| RFI-139 | Mechanical | VAV box access clearance in Room 425 | MEP Engineer | 2026-06-03 | 149 |
| RFI-145 | Mechanical | Condensate drain routing at Level 2 | MEP Engineer | 2026-06-11 | 141 |
| RFI-155 | Mechanical | Exhaust fan EF-1 location | MEP Engineer | 2026-06-22 | 130 |
| RFI-158 | Plumbing | Sink rough-in height in Room 336 | MEP Engineer | 2026-07-02 | 120 |
| RFI-176 | Mechanical | RTU-12 curb dimension mismatch | MEP Engineer | 2026-07-22 | 100 |
| RFI-224 | Electrical | Receptacle heights in Exam 312 | MEP Engineer | 2026-09-24 | 36 |
| RFI-233 | Electrical | Receptacle heights in Exam 118 | MEP Engineer | 2026-10-09 | 21 |
| RFI-243 | Electrical | Receptacle heights in Exam 104 | MEP Engineer | 2026-10-29 | 1 |
| RFI-248 | Architectural | Window sill height in Room 334 | Architect | 2026-10-29 | 1 |

**What it means:** this is a ball-in-court problem with one name on it. Three of these are the same question (receptacle heights in exam rooms) asked room by room, which suggests one global answer from the MEP Engineer would close several at once.

## 3. How many RFIs were submitted each month?

![RFIs per month](outputs/rfis_per_month.png)

| Month | RFIs | Month | RFIs |
|---|---|---|---|
| 2025-11 | 5 | 2026-05 | **32** |
| 2025-12 | 17 | 2026-06 | 24 |
| 2026-01 | 18 | 2026-07 | 19 |
| 2026-02 | 13 | 2026-08 | 25 |
| 2026-03 | 24 | 2026-09 | 18 |
| 2026-04 | 24 | 2026-10 | 19 |

**What it means:** RFIs ramped up through spring and peaked in May 2026 (32), which lines up with when MEP rough-in would be in full swing on a 4-story steel MOB. Volume is still about 19 a month, so the RFI process is far from done.

## How to check a number by hand (Structural average = 5.17 days)

1. Open `rfi_log.csv` in Excel.
2. In M1 type `days`. In M2 type `=IF(I2="","",I2-B2)` and fill down to row 251.
3. If column M shows dates, format it as Number.
4. In an empty cell: `=AVERAGEIFS(M:M,C:C,"Structural",J:J,"Closed")` → **5.17**.
5. Extra check: `=SUMIFS(M:M,C:C,"Structural",J:J,"Closed")` → 181 and `=COUNTIFS(C:C,"Structural",J:J,"Closed")` → 35. 181 / 35 = 5.17.

The script prints the same 35 RFIs, 181 total days, 5.17 average at the end of its run.

## 4. My question: which RFIs do we push at this week's OAC meeting, and whose court is the ball in?

**Why it matters:** an unanswered RFI is a crew that cannot finish an area. On a medical office building, most of the open questions are MEP, and MEP rough-in gets buried behind drywall and ceilings. A PM needs a one-page list, oldest first, that names who owes each answer, so the meeting talks about the five things that matter instead of re-reading the whole log.

**Prompt I used:**

> I'm the PM and I want a handout for this week's OAC meeting. Using rfi_log.csv and the same rules as before (calendar days, leave Void out, as-of date 2026-10-30 from README.md), make an Excel file of every open RFI that is past due, oldest first, with who the ball is in court with, days past due, days open, and cost impact, plus an empty column for meeting notes. Add a sheet for open RFIs due in the next 7 days and a sheet that totals past-due RFIs by who owes the answer. Save it as outputs/OAC_Past_Due_RFIs.xlsx, make a chart of the past-due RFIs saved in outputs/, add a section to REPORT.md with the answer, and tell me how I can check one of the numbers myself in Excel.

**Script:** `oac_past_due_list.py` → [`outputs/OAC_Past_Due_RFIs.xlsx`](outputs/OAC_Past_Due_RFIs.xlsx) (sheets: Past Due, Due Next 7 Days, Ball in Court, Notes) and the chart below.

![Past-due RFIs, oldest first](outputs/past_due_by_assignee.png)

**Answer:**

| | RFIs |
|---|---|
| Open RFIs | 17 |
| Past due | 13 |
| Due in the next 7 days (by 11/06/2026) | 4 |

| Ball in court | Past-due RFIs | Oldest (days past due) | Avg days past due | Cost impact Yes or TBD |
|---|---|---|---|---|
| MEP Engineer | **12** | 211 | 118.6 | 7 |
| Architect | 1 | 1 | 1.0 | 1 |

- **16 of the 17 open RFIs are with the MEP Engineer**, including all 4 that come due next week (two sprinkler questions, a medical gas outlet count, and a Level 4 condensate drain). The problem is not "RFIs" in general; it is one reviewer.
- Nine past-due RFIs are more than 100 days late. On a real job these have probably been worked around in the field already, which is its own risk: work may have been installed on a guess that the eventual answer does not match.
- **The same question keeps coming back room by room.** "Receptacle heights in Exam ___" is on the list three times (RFI-224, 233, 243) and "RTU curb dimension mismatch" twice (RFI-093, 176). Asking the MEP Engineer for one global answer (a typical exam room receptacle height, one RTU curb detail) would close several at once and stop new ones.
- Suggested OAC ask: the MEP Engineer commits to dates on the 9 RFIs over 100 days late, and gives one blanket answer for the receptacle-height series.

**How to check it by hand (RFI-079, 211 days past due):**

1. Open `rfi_log.csv` in Excel and filter column J (status) to **Open**: 17 rows.
2. In an empty column next to them type `=DATE(2026,10,30)-H2` (H is `date_required`) and fill down; format as Number.
3. RFI-079 is due 4/2/2026, so 10/30/2026 − 4/2/2026 = **211** days. Any row with a positive number is past due: you should count **13**.
4. Filter column G (`assigned_to`) to **MEP Engineer** while still filtered to Open: you should see **16** rows.
