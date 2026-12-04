SELECT department_id AS department_id,
       COUNT(*) AS transaction_count,
       SUM(amount_minor) AS actual_spend_minor
FROM transactions
GROUP BY department_id
ORDER BY department_id;
