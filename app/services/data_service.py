"""Read the SQLite records used by the dashboard."""

from contextlib import closing

from src.analytics.budget_variance import budget_comparisons
from src.database.connection import connect_database


def load_dashboard_data(database_path=None):
    with closing(connect_database(database_path)) as connection:
        transactions = [
            dict(row) for row in connection.execute(
                "SELECT * FROM transactions ORDER BY transaction_date, transaction_id"
            )
        ]
        comparisons = budget_comparisons(connection)
    return transactions, comparisons
