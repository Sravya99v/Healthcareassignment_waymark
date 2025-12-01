import pandas as pd

# ================================================================
# STEP 1: Generate patient enrollment spans (continuous months merged)
# ================================================================

print("\nSTEP 1: Generating patient_enrollment_span.csv ...")

# Load Excel source files
pat = pd.read_excel("patient_id_month_year.xlsx")
vis = pd.read_excel("outpatient_visits_file.xlsx")

# Date format standardization
pat['month_year'] = pd.to_datetime(pat['month_year'])
pat = pat.sort_values(["patient_id", "month_year"])

# Detect TRUE continuity by checking if next row = previous + 1 month
pat['expected_next'] = pat['month_year'] + pd.offsets.MonthBegin(1)
pat['is_continuous'] = pat.groupby('patient_id')['month_year'].shift(-1) == pat['expected_next']

# Create grouping points for non-continuous breaks
pat['group'] = (~pat['is_continuous'].shift(fill_value=False)).cumsum()

# Generate continuous enrollment spans
span = pat.groupby(['patient_id','group']).agg(
    enrollment_start_date=('month_year','min'),
    enrollment_end_date=('month_year','max')
).reset_index()

span['enrollment_end_date'] = span['enrollment_end_date'] + pd.offsets.MonthEnd(0)
# ==============================================================

span.to_csv("patient_enrollment_span.csv", index=False)
print(f"✔ Step 1 Completed — Final continuous spans generated: {len(span)}")


# ================================================================
# STEP 2: Outpatient visit aggregation
# ================================================================

print("\nSTEP 2: Generating result.csv ...")

vis['date'] = pd.to_datetime(vis['date'])

# Merge visits to spans
merged = span.merge(vis, on='patient_id', how='left')

# Keep only visits within span window
merged = merged[(merged['date'] >= merged['enrollment_start_date']) &
                (merged['date'] <= merged['enrollment_end_date'])]

# Final aggregation per span
result = merged.groupby(['patient_id','enrollment_start_date','enrollment_end_date']).agg(
    ct_outpatient_visits=('outpatient_visit_count','sum'),
    ct_days_with_outpatient_visit=('date','nunique')
).reset_index()

result.to_csv("result.csv", index=False)

print("\n✔ Step 2 Completed — Distinct ct_days_with_outpatient_visit values:",
      result['ct_days_with_outpatient_visit'].nunique())


# ================================================================
# FINAL ANSWERS FOR SUBMISSION (DISPLAY ON CONSOLE)
# ================================================================

Answer1 = len(span)
Answer2 = result['ct_days_with_outpatient_visit'].nunique()

print("\n==================== FINAL ASSIGNMENT ANSWERS ====================")
print(f"Answer 1 → Number of rows in patient_enrollment_span.csv = {Answer1}")
print(f"Answer 2 → Distinct values of ct_days_with_outpatient_visit = {Answer2}")
print("==================================================================\n")

print("Processing Completed Successfully 🎉")
print("Files Generated:")
print("👉 patient_enrollment_span.csv")
print("👉 result.csv\n")