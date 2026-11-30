# HR attrition and engagement

> Synthetic case study. The data is fictional and was generated for this project. Analysis in Python (pandas); a Power BI draft is also included but not tested (see "Power BI status").

## Business question
Which departments and tenure bands had the highest attrition, and did leavers report lower engagement than people who stayed?

## Key findings
- **Attrition was 18.0%** (54 of 300 employees on payroll at 1 Jan 2025). 40 of the 54 leavers (74.1%) left voluntarily.
- **Sales is the hotspot:** 35.0% (21 of 60), and 39% of all leavers. Then Marketing 20.0%, Operations 17.1%, Engineering 12.5%, Finance 6.7% and HR 5.0%. Data Science has no employees.
- **New joiners leave most:** 35.0% under 1 year of tenure, 17.5% for 1 to 3 years, 10.0% for 3 years or more.
- **By location:** Cairo 20.8%, Dubai 18.0%, Alexandria 15.9%, Riyadh 13.2%.
- **Leavers reported lower engagement:** 2.67 against 3.94 for stayers (a gap of 1.26). Sales also has the lowest average engagement (3.49).

![attrition by department tenure](images/attrition_by_department_tenure.svg)
![engagement leavers vs stayers](images/engagement_leavers_vs_stayers.svg)

## Method
Cleaning rules (same as `Queries.pq`):
- 3 rows had hire and leave dates swapped. They were swapped back.
- 6 engagement scores of 99 are a placeholder and were set to missing. With 40 existing blanks, 254 valid scores remain (205 stayers, 49 leavers).
- Tenure is measured at 1 Jan 2025. Attrition % = leavers / employees at the start of the year.

## Validation
`analysis.py` asserts 300 unique employees, 3 swapped rows fixed, 54 leavers, 40 voluntary, 254 valid scores and the two engagement averages. The checks pass. `Expected_Results.json` holds the same reference figures.

## What I would check next
1. Sales: onboarding and first-year support, since the highest department and the shortest tenure band overlap.
2. Compare engagement before people leave, if survey timing allows.
3. Check why Cairo is above the other locations.

## Limits
Small synthetic sample. Low engagement is an association, not a proven cause of leaving. Small departments give unstable rates (HR is 1 of 20). Engagement is missing for 5 leavers.

## Files
`Synthetic_Inputs.xlsx`, `analysis.py`, `Expected_Results.json`, `Queries.pq`, `Measures.dax`, `.pbix` draft.

## Run it
```
pip install -r requirements.txt
python analysis.py
```
Reads `Synthetic_Inputs.xlsx`, runs the checks, prints the tables, and writes the CSV summaries and the charts in `images/`.

## Power BI status
A generated `.pbix` draft is included. It has not been opened or tested in Power BI Desktop, and the M and DAX in `Queries.pq` and `Measures.dax` have not been run there. Relationships, refresh, visuals and slicers still need native testing. Every number in this README comes from `analysis.py` (pandas), not from Power BI.

---
Synthetic data, prepared with assistant support. Not prior independent work and not a real company engagement. No employer or customer data is included.
