-- BRICKVIEW: PROPERTY & PRICING ANALYSIS
-- SQLite SQL | Based on the inspected BrickView schema
-- Q01. What is the average listing price by city?
SELECT city, ROUND(AVG(price), 2) AS average_listing_price
FROM listings
GROUP BY city
ORDER BY average_listing_price DESC;

-- Q02. What is the average price per square foot by property type?
SELECT property_type,
       ROUND(AVG(price / NULLIF(area_sqft, 0)), 2) AS average_price_per_sqft
FROM listings
GROUP BY property_type
ORDER BY average_price_per_sqft DESC;

-- Q03. How does furnishing status impact property prices?
SELECT pa.furnishing_status,
       COUNT(*) AS total_properties,
       ROUND(AVG(l.price), 2) AS average_listing_price
FROM listings l
JOIN property_attributes pa ON pa.listing_id = l.listing_id
GROUP BY pa.furnishing_status
ORDER BY average_listing_price DESC;

-- Q04. Do properties closer to metro stations command higher prices?
SELECT
    CASE
        WHEN pa.metro_distance_km < 1 THEN 'Within 1 km'
        WHEN pa.metro_distance_km <= 3 THEN '1-3 km'
        WHEN pa.metro_distance_km <= 5 THEN '3-5 km'
        ELSE 'Above 5 km'
    END AS metro_distance_category,
    COUNT(*) AS total_properties,
    ROUND(AVG(l.price), 2) AS average_listing_price
FROM listings l
JOIN property_attributes pa ON pa.listing_id = l.listing_id
GROUP BY metro_distance_category
ORDER BY
    CASE metro_distance_category
        WHEN 'Within 1 km' THEN 1
        WHEN '1-3 km' THEN 2
        WHEN '3-5 km' THEN 3
        ELSE 4
    END;

-- Q05. Are rented properties priced differently from non-rented ones?
SELECT
    CASE WHEN pa.is_rented = 1 THEN 'Rented' ELSE 'Not Rented' END AS rental_status,
    COUNT(*) AS total_properties,
    ROUND(AVG(l.price), 2) AS average_listing_price
FROM listings l
JOIN property_attributes pa ON pa.listing_id = l.listing_id
GROUP BY pa.is_rented
ORDER BY pa.is_rented DESC;

-- Q06. How do bedrooms and bathrooms affect pricing?
SELECT pa.bedrooms, pa.bathrooms,
       COUNT(*) AS total_properties,
       ROUND(AVG(l.price), 2) AS average_listing_price
FROM listings l
JOIN property_attributes pa ON pa.listing_id = l.listing_id
GROUP BY pa.bedrooms, pa.bathrooms
ORDER BY pa.bedrooms, pa.bathrooms;

-- Q07. Do properties with parking and power backup sell at higher prices?
SELECT
    CASE WHEN pa.parking_available = 1 THEN 'Available' ELSE 'Not Available' END AS parking_status,
    CASE WHEN pa.power_backup = 1 THEN 'Available' ELSE 'Not Available' END AS power_backup_status,
    COUNT(s.listing_id) AS sold_properties,
    ROUND(AVG(s.sale_price), 2) AS average_sale_price
FROM property_attributes pa
JOIN sales s ON s.listing_id = pa.listing_id
GROUP BY pa.parking_available, pa.power_backup
ORDER BY average_sale_price DESC;

-- Q08. How does year built influence listing price?
SELECT
    CASE
        WHEN pa.year_built < 2000 THEN 'Before 2000'
        WHEN pa.year_built <= 2010 THEN '2000-2010'
        WHEN pa.year_built <= 2020 THEN '2011-2020'
        ELSE 'After 2020'
    END AS construction_period,
    COUNT(*) AS total_properties,
    ROUND(AVG(l.price), 2) AS average_listing_price
FROM listings l
JOIN property_attributes pa ON pa.listing_id = l.listing_id
GROUP BY construction_period
ORDER BY
    CASE construction_period
        WHEN 'Before 2000' THEN 1
        WHEN '2000-2010' THEN 2
        WHEN '2011-2020' THEN 3
        ELSE 4
    END;

-- Q09. Which cities have the highest average property prices?
SELECT city, COUNT(*) AS total_listings,
       ROUND(AVG(price), 2) AS average_property_price
FROM listings
GROUP BY city
ORDER BY average_property_price DESC
LIMIT 5;

-- Q10. How are properties distributed across price buckets?
SELECT
    CASE
        WHEN price < 2000000 THEN 'Below 20 Lakhs'
        WHEN price < 2500000 THEN '20-25 Lakhs'
        WHEN price < 3000000 THEN '25-30 Lakhs'
        ELSE 'Above 30 Lakhs'
    END AS price_category,
    COUNT(*) AS total_properties,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM listings), 2) AS percentage
FROM listings
GROUP BY price_category
ORDER BY
    CASE price_category
        WHEN 'Below 20 Lakhs' THEN 1
        WHEN '20-25 Lakhs' THEN 2
        WHEN '25-30 Lakhs' THEN 3
        ELSE 4
    END;
