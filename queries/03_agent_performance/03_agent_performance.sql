-- BRICKVIEW: AGENT PERFORMANCE
-- SQLite SQL | Based on the inspected BrickView schema

-- Q19. Which agents have closed the most sales?
SELECT a.agent_id, a.name,
       COUNT(s.listing_id) AS total_sales_closed
FROM agents a
JOIN listings l ON l.agent_id = a.agent_id
JOIN sales s ON s.listing_id = l.listing_id
GROUP BY a.agent_id, a.name
ORDER BY total_sales_closed DESC;

-- Q20. Who are the top agents by total sales revenue?
SELECT a.agent_id, a.name,
       COUNT(s.listing_id) AS properties_sold,
       ROUND(SUM(s.sale_price), 2) AS total_sales_revenue
FROM agents a
JOIN listings l ON l.agent_id = a.agent_id
JOIN sales s ON s.listing_id = l.listing_id
GROUP BY a.agent_id, a.name
ORDER BY total_sales_revenue DESC
LIMIT 10;

-- Q21. Which agents close deals fastest?
-- Uses the agent-level avg_closing_days field supplied in the agents dataset.
SELECT agent_id, name, deals_closed, avg_closing_days
FROM agents
WHERE deals_closed > 0
ORDER BY avg_closing_days ASC
LIMIT 10;

-- Q22. Does experience correlate with deals closed?
-- This groups agents by experience. Use the result to assess the trend;
-- it is not, by itself, a formal correlation coefficient.
SELECT experience_years,
       COUNT(*) AS number_of_agents,
       ROUND(AVG(deals_closed), 2) AS average_deals_closed,
       SUM(deals_closed) AS total_deals_closed
FROM agents
GROUP BY experience_years
ORDER BY experience_years;

-- Q23. Do agents with higher ratings close deals faster?
SELECT agent_id, name, rating, deals_closed, avg_closing_days
FROM agents
WHERE avg_closing_days IS NOT NULL
ORDER BY rating DESC, avg_closing_days ASC;

-- Q24. What is the average commission earned by each agent?
-- Assumption: commission_rate is stored as a percentage (e.g. 3.5 means 3.5%).
SELECT a.agent_id, a.name,
       COUNT(s.listing_id) AS properties_sold,
       ROUND(AVG(s.sale_price * a.commission_rate / 100.0), 2) AS average_commission_per_sale,
       ROUND(SUM(s.sale_price * a.commission_rate / 100.0), 2) AS total_commission_earned
FROM agents a
JOIN listings l ON l.agent_id = a.agent_id
JOIN sales s ON s.listing_id = l.listing_id
GROUP BY a.agent_id, a.name
ORDER BY total_commission_earned DESC;

-- Q25. Which agents currently have the most active listings?
SELECT a.agent_id, a.name,
       COUNT(l.listing_id) AS active_listings
FROM agents a
JOIN listings l ON l.agent_id = a.agent_id
LEFT JOIN sales s ON s.listing_id = l.listing_id
WHERE s.listing_id IS NULL
GROUP BY a.agent_id, a.name
ORDER BY active_listings DESC;
