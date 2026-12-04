WITH actual AS (
    SELECT substr(transaction_date, 1, 7) || '-01' AS month,
           department_id, category_id, SUM(amount_minor) AS actual_spend_minor
    FROM transactions
    GROUP BY 1, 2, 3
),
comparison_keys AS (
    SELECT month, department_id, category_id FROM actual
    UNION
    SELECT month, department_id, category_id FROM monthly_budgets
)
SELECT k.month, k.department_id, k.category_id,
       COALESCE(a.actual_spend_minor, 0) AS actual_spend_minor,
       b.budget_amount_minor,
       COALESCE(a.actual_spend_minor, 0) - b.budget_amount_minor AS variance_minor
FROM comparison_keys AS k
LEFT JOIN actual AS a USING (month, department_id, category_id)
LEFT JOIN monthly_budgets AS b USING (month, department_id, category_id)
ORDER BY k.month, k.department_id, k.category_id;
