SELECT category_id AS category_id,
       COUNT(*) AS transaction_count,
       SUM(amount_minor) AS actual_spend_minor
FROM transactions
GROUP BY category_id
ORDER BY category_id;
