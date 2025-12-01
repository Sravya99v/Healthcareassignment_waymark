Answers

Answer 1 → Number of rows in patient_enrollment_span.csv = 3105

Answer 2 → Distinct values of ct_days_with_outpatient_visit in result.csv = 32



Overview of the Task

The assignment consists of:

1. Building patient enrollment spans

Convert monthly coverage data into continuous enrollment periods.

Identify gaps between months for each patient.

Create a start date and end date for each enrollment span.

2. Calculating outpatient visit metrics

Merge enrollment spans with outpatient visit records.

Count:

Total number of outpatient visits within each span.

Number of unique visit days within each span.

🧪 Technologies Used

Python

Pandas

Excel/CSV processing



code implementation



import pandas as pd

# ============================= STEP 1 =============================
# Load both Excel files — patient month data & outpatient visit data
pat = pd.read_excel("patient_id_month_year.xlsx")
vis = pd.read_excel("outpatient_visits_file.xlsx")

# Convert month_year into actual datetime format so Python interprets it correctly
pat['month_year'] = pd.to_datetime(pat['month_year'])

# Sort so monthly sequence for each patient is properly aligned
pat = pat.sort_values(["patient_id", "month_year"])

# Expected next month = current month + 1 month
# If the next row does NOT equal this, that means break in continuity
pat['expected_next'] = pat['month_year'] + pd.offsets.MonthBegin(1)
pat['is_continuous'] = pat.groupby('patient_id')['month_year'].shift(-1) == pat['expected_next']

# When a month is not continuous → Start a new enrollment span group
pat['group'] = (~pat['is_continuous'].shift(fill_value=False)).cumsum()

# Now group by patient_id and each span and generate start & end of enrollment period
span = pat.groupby(['patient_id','group']).agg(
    enrollment_start_date=('month_year','min'),
    enrollment_end_date=('month_year','max')
).reset_index()

# Convert end date into the LAST DAY of the month
span['enrollment_end_date'] = span['enrollment_end_date'] + pd.offsets.MonthEnd(0)

# Save first output as required
span.to_csv("patient_enrollment_span.csv", index=False)


# ============================= STEP 2 =============================
# Convert visit date column properly
vis['date'] = pd.to_datetime(vis['date'])

# Merge visits to span file so we can filter visits only inside start–end range
merged = span.merge(vis, on='patient_id', how='left')

# Keep only rows where visit dates fall INSIDE enrollment ranges
merged = merged[(merged['date'] >= merged['enrollment_start_date']) &
                (merged['date'] <= merged['enrollment_end_date'])]

# Aggregate required values:
# ct_outpatient_visits → total number of visits within span
# ct_days_with_outpatient_visit → number of unique visit dates in that span
result = merged.groupby(['patient_id','enrollment_start_date','enrollment_end_date']).agg(
    ct_outpatient_visits=('outpatient_visit_count','sum'),
    ct_days_with_outpatient_visit=('date','nunique')
).reset_index()

# Save final assignment output
result.to_csv("result.csv", index=False)
