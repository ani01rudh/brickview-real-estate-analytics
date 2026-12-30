
-- Query 30: Properties taking more than 90 days to sell

SELECT
    listing_id,
    sale_price,
    date_sold,
    days_on_market

FROM sales

WHERE days_on_market > 90

ORDER BY days_on_market DESC

LIMIT 20;




