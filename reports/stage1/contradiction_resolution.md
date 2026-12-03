# Stage 1 Audit Contradiction Resolution

All results below were recomputed directly from the original CSV files. No Session 1 statement was accepted without direct verification.

## Workforce Duplicate Counts

- `duplicate_rows_above_first_occurrence`: 7544
- `rows_involved_in_repeated_ids`: 9831
- `repeated_employee_id_values`: 2287

**Resolution:** The Session 1 values 7,544 and 9,831 are both correct but measure different things: 7,544 is rows beyond the first occurrence per employee_id, while 9,831 is all rows whose employee_id occurs more than once.

## Delivery Time Equality

- `equality_count`: 0
- `mismatch_count`: 25000
- `joined_rows`: 25000

**Resolution:** Direct verification found 0 equal values and 25,000 mismatches. The Session 1 table row was labelled under 'Violations' and should be read as 25,000 mismatch violations, not 25,000 equal timestamps.

## Full Row Duplicates Vs Employee Id Duplicates

- `full_row_duplicates_by_file`: {'orders': 0, 'inventory': 0, 'picking': 0, 'delivery': 0, 'workforce': 0}
- `workforce_duplicate_employee_rows`: 7544

**Resolution:** Zero full-row duplicates and repeated employee_id values are compatible: workforce rows differ in other columns while reusing the same employee_id.

## Delay Label Sign Vs Magnitude

- `positive_delay_agreement_rows`: 99734
- `breached_rows_with_zero_delay`: 266
- `not_breached_rows_with_positive_delay`: 0
- `non_negative_delay_rows`: 100000
- `magnitude_mismatch_rows`: 9875

**Resolution:** Direct verification found no negative supplied delays and no not-breached row with positive delay, but 266 breached rows have delay 0.0. Strict positive-delay agreement is therefore 99,734/100,000, not 100,000/100,000. The supplied label still matches the timestamp rule in all 100,000 rows, and delay magnitude remains unreconciled.

## Inventory Accuracy Formula

- `exact_float_tolerance_matches`: 23277
- `matches_when_rounded_to_1_decimal`: 40000
- `max_abs_difference_before_rounding`: 0.04999999999999716

**Resolution:** The formula min(physical/system, 1) * 100 matches all 40,000 rows when rounded to one decimal place, which is the precision of the supplied column. The Session 1 phrase 'exactly follows' should be read as matching at the supplied one-decimal precision, not bit-exact float equality.

Data classification: SYNTHETIC_DEMONSTRATION_DATA.
