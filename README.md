# Insurance Claims Analysis

A small graduate portfolio project that demonstrates CSV data import, validation, relational data storage and SQL reporting using Python and SQLite.

## Business problem

An insurance operations team wants a basic overview of claim volumes and costs. This project answers five questions:

- How many claims were received, paid, rejected and pending?
- Which insurance categories account for the highest claim costs?
- Which provinces have the highest average claim value?
- How do total claim amounts change each month?
- What percentage of decided claims are approved in each category?

## Tools and requirements

Python 3.10+ and SQLite (included with Python). No additional libraries or paid services are required.

## Run the project

From the repository folder:

```bash
python analysis.py
python -m unittest -v
```

Open [reports/summary.md](reports/summary.md) to view the generated report. You can also regenerate the fictional dataset:

```bash
python data/generate_sample.py
```

## Project structure

| File | Purpose |
|---|---|
| `analysis.py` | Database schema, CSV validation, SQL queries and report generation |
| `data/claims.csv` | 60 fictional claims |
| `data/generate_sample.py` | Reproducible sample data generator |
| `test_analysis.py` | Automated tests for import, business logic and reporting |
| `reports/summary.md` | Generated report from the sample dataset |

## Example results

The generated report shows 60 claims, with R983,650 claimed and R630,900 paid under the simulation's simplified payment assumption. Motor claims have the largest total claimed amount (R512,700).

| Status | Count |
|---|---:|
| Paid | 37 |
| Rejected | 11 |
| Pending | 12 |

These are results from synthetic data, not findings about an actual insurer or the South African insurance market.

## What the project demonstrates

- Python functions and CSV handling
- SQL table creation, constraints and parameterized inserts
- Data validation and transaction rollback
- SQL aggregation, CASE statements, GROUP BY and ordering
- Reporting, distinction between claim counts and approval rates, and automated unit tests

## Limitations

The dataset contains invented claim records, no personal data, no policy exposure and only three months of data. Amounts are whole rand. Paid claims are assumed to be fully settled, and the database is in memory. Therefore the output is not suitable for real-world pricing, underwriting or risk decisions.

## Learning exercises

This is an AI-assisted independent portfolio starter for practice, not historical college coursework or an employer project. Try these exercises before presenting it as evidence of your own skills:

1. Add a new claim to the CSV and explain how the totals change.
2. Write a query that filters claims above R20,000.
3. Add a test rejecting an invalid claim status.
4. Add a CSV export for the category report and open it in Excel.
5. Explain why the approval rate excludes pending claims and why the claim IDs must be unique.

Commit your changes with descriptive messages and be ready to explain the queries and design decisions in an interview.
