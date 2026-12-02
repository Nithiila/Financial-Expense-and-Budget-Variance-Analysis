# Exploratory analysis of synthetic expenses

Analyzed 2,400 transactions dated 2026-01-01 through 2026-12-31. Total expenses were 879,659.72 in reporting currency.

## Amount distribution

| Statistic | Amount |
| --- | ---: |
| Minimum | 5.96 |
| 25th percentile | 63.40 |
| Median | 171.96 |
| Mean | 366.52 |
| 75th percentile | 416.65 |
| 95th percentile | 1,351.25 |
| Maximum | 14,007.22 |

## Spending by department

| Department | Actual spend |
| --- | ---: |
| OPS | 281,864.01 |
| ENG | 278,147.76 |
| MKT | 173,286.70 |
| FIN | 146,361.25 |

## Spending by category

| Category | Actual spend |
| --- | ---: |
| SERVICES | 379,700.20 |
| TRAVEL | 261,348.04 |
| SOFTWARE | 187,383.20 |
| SUPPLIES | 51,228.28 |

## Spending by vendor

| Vendor | Actual spend |
| --- | ---: |
| V004 | 379,700.20 |
| V003 | 261,348.04 |
| V001 | 187,383.20 |
| V002 | 51,228.28 |

## Spending by month

| Month | Actual spend |
| --- | ---: |
| 2026-01 | 64,606.40 |
| 2026-02 | 85,747.89 |
| 2026-03 | 67,731.56 |
| 2026-04 | 78,860.23 |
| 2026-05 | 56,511.86 |
| 2026-06 | 88,502.54 |
| 2026-07 | 80,126.85 |
| 2026-08 | 69,767.77 |
| 2026-09 | 80,503.29 |
| 2026-10 | 70,858.60 |
| 2026-11 | 67,206.32 |
| 2026-12 | 69,236.41 |

## Budget coverage and preliminary variance

- 191 groups have a budget, including 1 with a zero allocation and 0 without transactions.
- 1 groups have spending without a budget, totaling 1,177.18.
- Budgeted groups spent 878,482.54 against 767,185.83 in allocations. Actual-minus-budget variance was 111,296.71 (14.5%), with 114.5% utilization.
- Allocation groups above budget, below budget, and on budget numbered 113, 78, and 0, respectively.

Coverage uses calendar month, department, and category. Zero allocations contribute to amount variance and have no group-level percentage. Unbudgeted actuals remain outside variance totals.

## Observations and limitations

- 2026-06 had the highest monthly spend at 88,502.54. OPS led departments and SERVICES led categories.
- The maximum expense (14,007.22) exceeds the 95th percentile (1,351.25). Validation flagged 19 transactions for review.
- The generator seeds spending patterns and unusual amounts. Monthly variation cannot establish seasonality, and the category-to-vendor mapping constrains vendor comparisons.
- Results describe fictional positive expenses in one reporting currency. They support testing the analysis workflow and do not establish any real-world spending or fraud patterns.
