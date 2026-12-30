# BrickView – Real Estate Analytics Platform

## Project Overview
BrickView is a real estate analytics platform built using Python, SQL, and Streamlit. It helps analyze property listings, pricing trends, sales performance, and agent performance through interactive dashboards.

## Technologies Used
- Python
- SQL (SQLite)
- Streamlit
- Pandas
- Plotly

## Key Features
- Interactive real estate analytics dashboard
- Filters for city, property type, price, agent, and listing date
- Property pricing and sales visualizations
- City-level property map
- Property listings with CSV export
- CRUD operations for database management
- 30 SQL analysis queries across four categories

## Dataset
The project uses five datasets covering:
- Property listings
- Property attributes
- Real estate agents
- Sales records
- Buyer and financing information

## Project Structure
- `app.py` – Main Streamlit dashboard
- `pages/` – CRUD operations and SQL query pages
- `data/` – Raw and processed datasets
- `database/` – SQLite database
- `queries/` – SQL analysis queries
- `scripts/` – Database setup and utility scripts
- `Docs/` – Project documentation report

## How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/ani01rudh/brickview-real-estate-analytics.git
   ```

2. Navigate to the project folder:
   ```bash
   cd brickview-real-estate-analytics
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   streamlit run app.py
   ```

## Project Documentation

[View BrickView Project Report](Docs/BrickView%20Project%20Report.pdf)

## Author
Anirudh

