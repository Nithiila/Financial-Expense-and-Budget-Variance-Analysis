from src.data_validation.validation import validate_budgets, validate_transactions
from src.data_validation.validation_report import render_report


def test_transaction_errors_and_nonblocking_warning(tmp_path):
    path = tmp_path / "transactions.csv"
    path.write_text(
        "transaction_id,transaction_date,department_id,category_id,vendor_id,description,amount,payment_method\n"
        "001,2026-01-01,OPS,SOFTWARE,V001,Subscription,2000.00,CARD\n"
        "002,2026-02-30,UNKNOWN,UNKNOWN,V001, , -1.00,CARD\n"
        "003,2026-01-01,OPS,SOFTWARE,V001,Subscription,10.001,CARD\n"
        "003,2026-01-02,OPS,SOFTWARE,V001,Subscription,10,CARD\n",
        encoding="utf-8",
    )
    result = validate_transactions(path)
    assert result.total_records == 4
    assert [record["transaction_id"] for record in result.valid_records] == ["001"]
    assert {issue.column for issue in result.issues if issue.row == 3} == {
        "transaction_date", "department_id", "category_id", "description", "amount",
    }
    assert sum(issue.message == "Duplicate key." for issue in result.issues) == 2
    assert any(issue.column == "amount" and issue.row == 4 for issue in result.issues)
    assert render_report([result]).count("| Transactions | 4 | 1 | 3 | 8 | 1 |") == 1


def test_budget_grain_date_and_amount(tmp_path):
    path = tmp_path / "monthly_budgets.csv"
    path.write_text(
        "month,department_id,category_id,budget_amount\n"
        "2026-01-01,OPS,SOFTWARE,0.00\n"
        "2026-01-01,FIN,SOFTWARE,100.00\n"
        "2026-01-01,FIN,SOFTWARE,200.00\n"
        "2026-01-02,OPS,SOFTWARE,-1\n",
        encoding="utf-8",
    )
    result = validate_budgets(path)
    assert [record["budget_amount"] for record in result.valid_records] == ["0.00"]
    assert sum(issue.message == "Duplicate key." for issue in result.issues) == 2
    assert {issue.column for issue in result.issues if issue.row == 5} == {"month", "budget_amount"}


def test_missing_columns_and_unreadable_file(tmp_path):
    path = tmp_path / "monthly_budgets.csv"
    assert validate_budgets(path).has_errors
    path.write_text("month,department_id\n2026-01-01,OPS\n", encoding="utf-8")
    result = validate_budgets(path)
    assert result.total_records == 1
    assert result.valid_records == []
    assert result.issues[0].message == "Missing columns: budget_amount, category_id"
