"""Run from the repository root with python -m notebooks.profile_expenses."""

from decimal import Decimal
from pathlib import Path

import matplotlib
import pandas as pd

from src.data_validation.schema_definitions import BUDGET_KEY
from src.data_validation.validation import validate_budgets, validate_transactions

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import StrMethodFormatter


ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "reports" / "figures"


def money(cents):
    return f"{cents / 100:,.2f}"


def chart(values, directory, filename, title, monthly=False):
    destination = FIGURES / directory / filename
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, 4.4), layout="constrained")
    amounts = values / 100
    if monthly:
        ax.plot(values.index, amounts, marker="o", color="#16656f", linewidth=2)
        ax.tick_params(axis="x", rotation=40)
        ax.set_ylabel("Expense in reporting currency")
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.25)
    else:
        amounts = amounts.sort_values()
        ax.barh(amounts.index, amounts, color="#16656f")
        ax.set_xlabel("Expense in reporting currency")
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.set_axisbelow(True)
        ax.grid(axis="x", alpha=0.25)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main():
    raw = ROOT / "data" / "raw"
    transactions = validate_transactions(raw / "transactions.csv")
    budgets = validate_budgets(raw / "monthly_budgets.csv")
    for result in (transactions, budgets):
        if result.has_errors or not result.valid_records:
            raise SystemExit(f"{result.dataset} requires a nonempty, validated CSV.")

    tx = pd.DataFrame(transactions.valid_records)
    budget = pd.DataFrame(budgets.valid_records)
    tx["actual"] = tx["amount"].map(lambda value: int(Decimal(value) * 100))
    budget["budget"] = budget["budget_amount"].map(lambda value: int(Decimal(value) * 100))
    tx["month"] = tx["transaction_date"].str[:7] + "-01"
    keys = list(BUDGET_KEY)
    actual = tx.groupby(keys, as_index=False)["actual"].sum().astype({"actual": "Int64"})
    comparison = actual.merge(
        budget[keys + ["budget"]].astype({"budget": "Int64"}),
        on=keys, how="outer", validate="one_to_one", indicator=True,
    )
    allocated = comparison.loc[comparison["_merge"] != "left_only"].copy()
    allocated["actual"] = allocated["actual"].fillna(0).astype("int64")
    allocated["variance"] = allocated["actual"] - allocated["budget"]
    unbudgeted = comparison.loc[comparison["_merge"] == "left_only", "actual"]
    budget_total = int(allocated["budget"].sum())
    matched_actual = int(allocated["actual"].sum())
    total = int(tx["actual"].sum())
    if matched_actual + int(unbudgeted.sum()) != total:
        raise RuntimeError("Budget coverage does not reconcile to total actuals.")
    variance = matched_actual - budget_total
    variance_pct = f"{variance / budget_total:.1%}" if budget_total else "N/A"
    utilization = f"{matched_actual / budget_total:.1%}" if budget_total else "N/A"

    dates = tx["transaction_date"]
    months = pd.period_range(
        min(tx["month"].min(), budget["month"].min()),
        max(tx["month"].max(), budget["month"].max()),
        freq="M",
    ).astype(str)
    monthly = tx.groupby(tx["month"].str[:7])["actual"].sum().reindex(months, fill_value=0)
    summaries = [
        ("Department", tx.groupby("department_id")["actual"].sum().sort_values(ascending=False)),
        ("Category", tx.groupby("category_id")["actual"].sum().sort_values(ascending=False)),
        ("Vendor", tx.groupby("vendor_id")["actual"].sum().sort_values(ascending=False)),
        ("Month", monthly),
    ]
    amounts = tx["actual"]
    lines = [
        "# Exploratory analysis of synthetic expenses",
        "",
        f"Analyzed {len(tx):,} transactions dated {dates.min()} through {dates.max()}. "
        f"Total expenses were {money(total)} in reporting currency.",
        "",
        "## Amount distribution",
        "",
        "| Statistic | Amount |",
        "| --- | ---: |",
    ]
    for label, value in (
        ("Minimum", amounts.min()), ("25th percentile", amounts.quantile(0.25)),
        ("Median", amounts.median()), ("Mean", amounts.mean()),
        ("75th percentile", amounts.quantile(0.75)), ("95th percentile", amounts.quantile(0.95)),
        ("Maximum", amounts.max()),
    ):
        lines.append(f"| {label} | {money(value)} |")

    for label, values in summaries:
        lines.extend(("", f"## Spending by {label.lower()}", "", f"| {label} | Actual spend |", "| --- | ---: |"))
        lines.extend(f"| {key} | {money(value)} |" for key, value in values.items())

    lines.extend((
        "", "## Budget coverage and preliminary variance", "",
        f"- {len(allocated)} groups have a budget, including {(allocated['budget'] == 0).sum()} with a zero allocation "
        f"and {(allocated['_merge'] == 'right_only').sum()} without transactions.",
        f"- {len(unbudgeted)} groups have spending without a budget, totaling {money(unbudgeted.sum())}.",
        f"- Budgeted groups spent {money(matched_actual)} against {money(budget_total)} in allocations. "
        f"Actual-minus-budget variance was {money(variance)} ({variance_pct}), with {utilization} utilization.",
        f"- Allocation groups above budget, below budget, and on budget numbered "
        f"{(allocated['variance'] > 0).sum()}, {(allocated['variance'] < 0).sum()}, and "
        f"{(allocated['variance'] == 0).sum()}, respectively.",
        "",
        "Coverage uses calendar month, department, and category. Zero allocations contribute to amount "
        "variance and have no group-level percentage. Unbudgeted actuals remain outside variance totals.",
        "",
        "## Observations and limitations", "",
        f"- {monthly.idxmax()} had the highest monthly spend at {money(monthly.max())}. "
        f"{summaries[0][1].idxmax()} led departments and {summaries[1][1].idxmax()} led categories.",
        f"- The maximum expense ({money(amounts.max())}) exceeds the 95th percentile "
        f"({money(amounts.quantile(0.95))}). Validation flagged "
        f"{sum(issue.severity == 'warning' for issue in transactions.issues)} transactions for review.",
        "- The generator seeds spending patterns and unusual amounts. Monthly variation cannot establish "
        "seasonality, and the category-to-vendor mapping constrains vendor comparisons.",
        "- Results describe fictional positive expenses in one reporting currency. They support testing "
        "the analysis workflow and do not establish any real-world spending or fraud patterns.",
        "",
    ))

    chart(monthly, "expense_trends", "monthly_expenses.png", "Monthly synthetic expenses", monthly=True)
    chart(summaries[0][1], "department_analysis", "department_expenses.png", "Synthetic spending by department")
    chart(summaries[1][1], "category_analysis", "category_expenses.png", "Synthetic spending by category")
    (ROOT / "notebooks" / "synthetic_data_profile.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
