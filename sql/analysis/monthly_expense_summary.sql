SELECT substr(transaction_date, 1, 7) || '-01' AS month,
       COUNT(*) AS transaction_count,
       SUM(amount_minor) AS actual_spend_minor
FROM transactions
GROUP BY substr(transaction_date, 1, 7) || '-01'
ORDER BY month;
