-- BRICKVIEW: SALES & MARKET PERFORMANCE
-- SQLite SQL | Based on the inspected BrickView schema

-- Q11. What is the average days on market by city?
SELECT l.city, COUNT(*) AS sold_properties,
       ROUND(AVG(s.days_on_market), 2) AS average_days_on_market
FROM listings l
JOIN sales s ON s.listing_id = l.listing_id
GROUP BY l.city
ORDER BY average_days_on_market;

-- Q12. Which property types sell the fastest?
SELECT l.property_type, COUNT(*) AS sold_properties,
       ROUND(AVG(s.days_on_market), 2) AS average_days_on_market
FROM listings l
JOIN sales s ON s.listing_id = l.listing_id
GROUP BY l.property_type
ORDER BY average_days_on_market;

-- Q13. What percentage of properties are sold above listing price?
SELECT
    COUNT(*) AS total_sold_properties,
    SUM(CASE WHEN s.sale_price > l.price THEN 1 ELSE 0 END) AS sold_above_listing_price,
    ROUND(
        SUM(CASE WHEN s.sale_price > l.price THEN 1.0 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0), 2
    ) AS percentage_sold_above_listing
FROM sales s
JOIN listings l ON l.listing_id = s.listing_id;

-- Q14. What is the sale-to-list price ratio by city?
SELECT l.city,
       COUNT(*) AS sold_properties,
       ROUND(AVG(s.sale_price * 100.0 / NULLIF(l.price, 0)), 2) AS sale_to_list_ratio_percentage
FROM listings l
JOIN sales s ON s.listing_id = l.listing_id
GROUP BY l.city
ORDER BY sale_to_list_ratio_percentage DESC;

-- Q15. Which listings took more than 90 days to sell?
SELECT listing_id, sale_price, date_sold, days_on_market
FROM sales
WHERE days_on_market > 90
ORDER BY days_on_market DESC;

-- Q16. How does metro distance affect time on market?
SELECT
    CASE
        WHEN pa.metro_distance_km < 1 THEN 'Within 1 km'
        WHEN pa.metro_distance_km <= 3 THEN '1-3 km'
        WHEN pa.metro_distance_km <= 5 THEN '3-5 km'
        ELSE 'Above 5 km'
    END AS metro_distance_category,
    COUNT(s.listing_id) AS total_sold_properties,
    ROUND(AVG(s.days_on_market), 2) AS average_days_on_market
FROM listings l
JOIN sales s ON s.listing_id = l.listing_id
JOIN property_attributes pa ON pa.listing_id = l.listing_id
GROUP BY metro_distance_category
ORDER BY average_days_on_market;

-- Q17. What is the monthly sales trend?
SELECT
    strftime('%Y-%m', date_sold) AS sales_month,
    COUNT(listing_id) AS total_properties_sold,
    ROUND(SUM(sale_price), 2) AS total_sales_revenue,
    ROUND(AVG(sale_price), 2) AS average_sale_price
FROM sales
GROUP BY sales_month
ORDER BY sales_month;

-- Q18. Which properties are currently unsold?
SELECT l.listing_id, l.city, l.property_type, l.price,
       l.date_listed, l.agent_id
FROM listings l
LEFT JOIN sales s ON s.listing_id = l.listing_id
WHERE s.listing_id IS NULL
ORDER BY l.date_listed DESC;
