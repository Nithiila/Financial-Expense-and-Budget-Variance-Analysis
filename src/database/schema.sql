BEGIN IMMEDIATE;

CREATE TABLE IF NOT EXISTS departments (
    department_id TEXT PRIMARY KEY NOT NULL CHECK (length(trim(department_id)) > 0),
    department_name TEXT NOT NULL CHECK (length(trim(department_name)) > 0)
) STRICT;

CREATE TABLE IF NOT EXISTS expense_categories (
    category_id TEXT PRIMARY KEY NOT NULL CHECK (length(trim(category_id)) > 0),
    category_name TEXT NOT NULL CHECK (length(trim(category_name)) > 0)
) STRICT;

CREATE TABLE IF NOT EXISTS vendors (
    vendor_id TEXT PRIMARY KEY NOT NULL CHECK (length(trim(vendor_id)) > 0),
    vendor_name TEXT NOT NULL CHECK (length(trim(vendor_name)) > 0)
) STRICT;

CREATE TABLE IF NOT EXISTS payment_methods (
    payment_method TEXT PRIMARY KEY NOT NULL CHECK (length(trim(payment_method)) > 0),
    payment_method_name TEXT NOT NULL CHECK (length(trim(payment_method_name)) > 0)
) STRICT;

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY NOT NULL CHECK (length(trim(transaction_id)) > 0),
    transaction_date TEXT NOT NULL CHECK (
        transaction_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
        AND substr(transaction_date, 1, 4) <> '0000'
        AND date(transaction_date, '+0 days') IS transaction_date
    ),
    department_id TEXT NOT NULL REFERENCES departments (department_id),
    category_id TEXT NOT NULL REFERENCES expense_categories (category_id),
    vendor_id TEXT NOT NULL REFERENCES vendors (vendor_id),
    description TEXT NOT NULL CHECK (length(trim(description)) > 0),
    amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
    payment_method TEXT NOT NULL REFERENCES payment_methods (payment_method)
) STRICT;

CREATE TABLE IF NOT EXISTS monthly_budgets (
    month TEXT NOT NULL CHECK (
        month GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-01'
        AND substr(month, 1, 4) <> '0000'
        AND date(month, '+0 days') IS month
    ),
    department_id TEXT NOT NULL REFERENCES departments (department_id),
    category_id TEXT NOT NULL REFERENCES expense_categories (category_id),
    budget_amount_minor INTEGER NOT NULL CHECK (budget_amount_minor >= 0),
    PRIMARY KEY (month, department_id, category_id)
) STRICT;

CREATE INDEX IF NOT EXISTS idx_transactions_date
    ON transactions (transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_department_date
    ON transactions (department_id, transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_category_date
    ON transactions (category_id, transaction_date);
CREATE INDEX IF NOT EXISTS idx_budgets_department_month
    ON monthly_budgets (department_id, month);
CREATE INDEX IF NOT EXISTS idx_budgets_category_month
    ON monthly_budgets (category_id, month);

COMMIT;
