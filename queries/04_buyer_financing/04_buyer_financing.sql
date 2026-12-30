-- BRICKVIEW: BUYER & FINANCING BEHAVIOUR
-- SQLite SQL | Based on the inspected BrickView schema
-- Important schema mapping: buyers.sale_id references sales.listing_id.

-- Q26. What percentage of buyers are investors vs end users?
SELECT buyer_type,
       COUNT(*) AS total_buyers,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM buyers), 2) AS buyer_percentage
FROM buyers
GROUP BY buyer_type
ORDER BY total_buyers DESC;

-- Q27. Which cities have the highest loan uptake rate?
SELECT l.city,
       COUNT(*) AS total_buyers,
       SUM(CASE WHEN b.loan_taken = 1 THEN 1 ELSE 0 END) AS buyers_with_loans,
       ROUND(
           SUM(CASE WHEN b.loan_taken = 1 THEN 1.0 ELSE 0 END) * 100.0
           / NULLIF(COUNT(*), 0), 2
       ) AS loan_uptake_percentage
FROM buyers b
JOIN sales s ON s.listing_id = b.sale_id
JOIN listings l ON l.listing_id = s.listing_id
GROUP BY l.city
ORDER BY loan_uptake_percentage DESC;

-- Q28. What is the average loan amount by buyer type?
SELECT buyer_type,
       COUNT(*) AS total_buyers,
       SUM(CASE WHEN loan_taken = 1 THEN 1 ELSE 0 END) AS buyers_with_loans,
       ROUND(AVG(CASE WHEN loan_taken = 1 THEN loan_amount END), 2) AS average_loan_amount
FROM buyers
GROUP BY buyer_type
ORDER BY average_loan_amount DESC;

-- Q29. Which payment mode is most commonly used?
SELECT payment_mode,
       COUNT(*) AS total_transactions,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM buyers), 2) AS payment_percentage
FROM buyers
GROUP BY payment_mode
ORDER BY total_transactions DESC;

-- Q30. Do loan-backed purchases take longer to close?
-- The available measure is days_on_market (listing-to-sale duration),
-- not loan approval/processing time.
SELECT
    CASE WHEN b.loan_taken = 1 THEN 'Loan Taken' ELSE 'No Loan' END AS loan_status,
    COUNT(DISTINCT b.buyer_id) AS total_buyers,
    ROUND(AVG(s.days_on_market), 2) AS average_days_on_market
FROM buyers b
JOIN sales s ON s.listing_id = b.sale_id
GROUP BY b.loan_taken
ORDER BY average_days_on_market DESC;
