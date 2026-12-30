# BrickView SQL Query Pack

This pack contains all 30 business questions from the supplied BrickView project brief, organised into four SQLite SQL files.

## Files
- `01_property_pricing/01_property_pricing.sql` — Q01–Q10
- `02_sales_market/02_sales_market.sql` — Q11–Q18
- `03_agent_performance/03_agent_performance.sql` — Q19–Q25
- `04_buyer_financing/04_buyer_financing.sql` — Q26–Q30

## Schema details used
- `agents.agent_id` is referenced by `listings.agent_id`.
- `property_attributes.listing_id` is referenced by `listings.listing_id`.
- `sales.listing_id` is referenced by `listings.listing_id`.
- `buyers.sale_id` is referenced by `sales.listing_id` (the source column is named `sale_id` even though it stores the listing identifier).

## Important validation notes
1. Query 21 uses `agents.avg_closing_days`, the agent-level closing-time metric in the supplied schema.
2. Query 22 groups experience against deals closed. This supports trend inspection but is not a formal statistical correlation coefficient.
3. Query 24 assumes `commission_rate` is stored as a percentage (for example, 3.5 means 3.5%). Verify the raw values before treating the calculated commission as final.
4. Query 30 compares days on market for loan and non-loan buyers. The schema does not contain loan-processing duration, so this is an association with listing-to-sale duration, not proof of loan processing delay.
5. These queries are written against the schema supplied by the user. They should be run against the local database and their results checked before final submission.
