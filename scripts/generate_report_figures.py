"""Generate reporting figures from the loaded SQLite database."""

import argparse
from contextlib import closing
from pathlib import Path

from src.analytics.budget_variance import budget_comparisons, rollup_budget_comparisons
from src.analytics.expense_metrics import expenses_by_category, expenses_by_department
from src.analytics.monthly_trends import monthly_spending
from src.database.connection import connect_database
from src.visualization.expense_charts import category_spending_chart, department_spending_chart
from src.visualization.trend_charts import monthly_expense_chart
from src.visualization.variance_charts import budget_actual_chart, variance_ranking_chart


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db-path", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "reports" / "figures")
    args = parser.parse_args()

    with closing(connect_database(args.db_path)) as db:
        transactions = db.execute(
            "SELECT transaction_date, department_id, category_id, amount_minor FROM transactions"
        ).fetchall()
        comparisons = budget_comparisons(db)
    if not transactions:
        parser.exit(1, "No transactions found in the database.\n")

    output = args.output_dir
    paths = [
        monthly_expense_chart(monthly_spending(transactions), output / "expense_trends" / "monthly_expenses.png"),
        department_spending_chart(expenses_by_department(transactions), output / "department_analysis" / "department_expenses.png"),
        category_spending_chart(expenses_by_category(transactions), output / "category_analysis" / "category_expenses.png"),
        budget_actual_chart(rollup_budget_comparisons(comparisons, "month"), "month", output / "budget_variance" / "budget_vs_actual.png"),
        variance_ranking_chart(rollup_budget_comparisons(comparisons, "department_id"), "department_id", output / "budget_variance" / "department_variance_ranking.png"),
    ]
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
