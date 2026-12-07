"""
check_duplicates.py  (Step 3 warm-up)

Checks rfi_log.csv for three kinds of duplicates:
  1. An RFI number (rfi_id) that appears more than once
  2. Rows that are exact copies of another row
  3. Possible duplicate QUESTIONS: two RFIs with the same subject
     submitted within 14 calendar days of each other

The script only READS rfi_log.csv. It never changes it.
Results are saved to outputs/possible_duplicate_rfis.csv.

How to run:  python check_duplicates.py
"""

from pathlib import Path

import pandas as pd  # pandas = a library for working with tables (like Excel in code)

# --- Settings -------------------------------------------------------------
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
WINDOW_DAYS = 14  # "within 14 days" from the assignment prompt

# Make the outputs folder if it does not exist yet
OUTPUT_DIR.mkdir(exist_ok=True)

# --- Step 1: load the log ---------------------------------------------------
# parse_dates tells pandas to treat these columns as real dates, not text,
# so we can subtract one date from another.
rfis = pd.read_csv(DATA_FILE, parse_dates=["date_submitted", "date_answered"])
print(f"Loaded {len(rfis)} RFIs from {DATA_FILE}\n")

# --- Check 1: repeated RFI numbers -------------------------------------------
# duplicated(keep=False) marks EVERY row whose rfi_id shows up more than once.
repeated_ids = rfis[rfis["rfi_id"].duplicated(keep=False)]
print(f"Check 1 - RFI numbers used more than once: {repeated_ids['rfi_id'].nunique()}")

# --- Check 2: exact copies of a whole row ------------------------------------
exact_copies = rfis[rfis.duplicated(keep=False)]
print(f"Check 2 - rows that are exact copies:       {len(exact_copies)}")

# --- Check 3: same subject within 14 days -------------------------------------
# Plan: sort by subject, then by date. Within each subject, compare every RFI
# with the one right before it. If the gap is 14 days or less, flag the pair.
# (Subjects are compared after trimming spaces and ignoring upper/lower case.)
rfis["subject_key"] = rfis["subject"].str.strip().str.lower()
ordered = rfis.sort_values(["subject_key", "date_submitted"]).reset_index(drop=True)

pairs = []
for _, group in ordered.groupby("subject_key"):
    rows = group.to_dict("records")  # turn the group into a simple list of rows
    for earlier, later in zip(rows, rows[1:]):  # look at neighbours: 1&2, 2&3, ...
        gap = (later["date_submitted"] - earlier["date_submitted"]).days
        if gap <= WINDOW_DAYS:
            pairs.append(
                {
                    "subject": later["subject"],
                    "first_rfi": earlier["rfi_id"],
                    "first_submitted": earlier["date_submitted"].date(),
                    "first_by": earlier["submitted_by"],
                    "first_status": earlier["status"],
                    "second_rfi": later["rfi_id"],
                    "second_submitted": later["date_submitted"].date(),
                    "second_by": later["submitted_by"],
                    "second_status": later["status"],
                    "days_apart": gap,
                    "same_submitter": earlier["submitted_by"] == later["submitted_by"],
                    # Clue for a human reviewer: if the first RFI was already
                    # answered before the second one was sent, the second one is
                    # more likely a FOLLOW-UP question than a true duplicate.
                    "first_answered_before_second": (
                        pd.notna(earlier["date_answered"])
                        and earlier["date_answered"] <= later["date_submitted"]
                    ),
                }
            )

pairs = pd.DataFrame(pairs)
print(f"Check 3 - same subject within {WINDOW_DAYS} days:    {len(pairs)} pairs\n")

if not pairs.empty:
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(pairs[["subject", "first_rfi", "second_rfi", "days_apart",
                     "first_by", "second_by", "first_status", "second_status",
                     "first_answered_before_second"]]
              .to_string(index=False))

pairs.to_csv(OUTPUT_DIR / "possible_duplicate_rfis.csv", index=False)
print(f"\nSaved the pairs to {OUTPUT_DIR / 'possible_duplicate_rfis.csv'}")
print("Note: a 'pair' is only a POSSIBLE duplicate. A person still has to read both RFIs")
print("to decide if it is a true duplicate or a legitimate follow-up question.")
