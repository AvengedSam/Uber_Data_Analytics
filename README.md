# NYC Taxi Trips: Star Schema, SQL and Power BI

A 100,000-trip sample of New York City's official yellow taxi records for January 2016, modelled as a star schema in Python, queried in SQL and reported in Power BI.

The repository is still called `Uber_Data_Analytics` from its 2023 version, but the data has always been NYC yellow taxi trips, not Uber.

![Power BI report: overview page](images/05-report-overview.png)

## Key findings

1. **Manhattan is the market.** It has 91.3% of pickups. Queens has only 5.7% of trips but 15.6% of revenue, because a Queens pickup is usually an airport run: $42.63 and 11 miles on average.
2. **Airports punch above their weight.** Trips to or from JFK, LaGuardia or Newark are 6.3% of trips but 20.3% of revenue, at $50.02 a trip against $13.17 for the rest.
3. **Demand and traffic move together.** Pickups peak at 18:00 and bottom out at 05:00, when cabs average 23 mph. The slowest hour is 08:00, at 11.1 mph.
4. **Cash tips are invisible.** Card trips tip 20.4% of the fare. Cash trips show 0% because the meter does not record cash tips, so tipping analysis has to use card trips only.
5. **The 23 January blizzard nearly stopped the city.** The sample has 721 trips that day, against about 3,700 on a normal Saturday. Demand took until the 27th to recover.
6. **The busiest pickup zones are all in Manhattan**, led by the Upper East Side and Midtown. Ranked by revenue instead, JFK and LaGuardia come first.

| | |
|---|---|
| ![Trips by borough](images/01-trips-by-borough.png) | ![Demand and speed by hour](images/02-demand-and-speed-by-hour.png) |
| ![Top pickup zones](images/03-top-pickup-zones.png) | ![Trips per day](images/04-trips-per-day.png) |

## The model

One fact table at trip grain and six dimensions. The location dimension plays two roles: pickup and drop-off.

```mermaid
erDiagram
    fact_trip }o--|| dim_date : "date_key"
    fact_trip }o--|| dim_hour : "pickup_hour"
    fact_trip }o--|| dim_location : "pickup_location_id"
    fact_trip }o--|| dim_location : "dropoff_location_id"
    fact_trip }o--|| dim_rate_code : "rate_code_id"
    fact_trip }o--|| dim_payment_type : "payment_type_id"
    fact_trip }o--|| dim_vendor : "vendor_id"
```

| Table | Grain | Rows | Notes |
|---|---|---|---|
| `fact_trip` | one trip | 100,000 | distance, minutes and every fare component |
| `dim_date` | calendar day | 31 | day of week, weekend flag |
| `dim_hour` | hour of day | 24 | part of day and its sort order |
| `dim_location` | taxi zone | 265 | borough, zone, TLC service zone |
| `dim_rate_code` | TLC rate code | 7 | standard, JFK, Newark, negotiated... |
| `dim_payment_type` | payment type | 6 | credit card, cash, no charge, dispute... |
| `dim_vendor` | meter vendor | 2 | the two technology providers |

The notebook checks that every foreign key resolves and that all 100,000 trips and $1,549,717.76 carry through unchanged. It then writes the tables to SQLite and to `star/*.csv`, and answers the questions above in SQL.

## Power BI

`powerbi/NYC Taxi Trips.pbip` is a Power BI project (PBIP, with TMDL and PBIR source files) built on the same star tables.

- **Role-playing dimension.** Pickup location is the active relationship. Drop-off location is inactive and used through `USERELATIONSHIP`, so the borough table shows pickups and drop-offs side by side.
- **Measures that respect filters.** Airport trips filter the two location key columns with `KEEPFILTERS`, so they combine with any slicer instead of replacing it. Card tip % is limited to card payments. Average speed is total miles over total hours, so long trips count for their duration.
- **Four pages, one navigation.** A navy sidebar holds a page navigator for Overview, When, Where and Money. The three slicers (day of week, part of day, payment type) are synced across pages.
- **Design.** Navy and amber only, rounded white cards with soft shadows, and the first KPI on each page filled navy. Amber always marks the point of the chart: the blizzard day, the weekend, the airports, the JFK flat fare.
- **Data straight from this repository.** A `DataRoot` parameter points at `star/` on GitHub, so the report refreshes with no gateway. To work offline, run `python -m http.server 8765 --directory star` and set `DataRoot` to `http://localhost:8765/`.

| When | Where | Money |
|---|---|---|
| ![When page](images/06-report-when.png) | ![Where page](images/07-report-where.png) | ![Money page](images/08-report-money.png) |

Every push runs two checks in GitHub Actions: unit tests on the star-schema CSVs (keys, grain, totals) and Microsoft's Best Practice Analyzer rules on the semantic model.

## Run it

```
pip install -r requirements.txt
jupyter notebook nyc_taxi_star_schema.ipynb
```

The notebook reads the committed sample in `data/`. To rebuild the sample from source, download the two TLC files listed in [`scripts/make_sample.py`](scripts/make_sample.py) and run:

```
python scripts/make_sample.py yellow_tripdata_2016-01.parquet taxi_zone_lookup.csv
```

The sample is seeded, so the same inputs always give the same 100,000 trips. Open the `.pbip` in Power BI Desktop to explore the report.

## Refined in 2026

This is a rebuild of my 2023 project.
- **Reproducible data.** The original committed only a 1 KB pivot of its source, so nobody could rerun it. The project now samples the official TLC records with a fixed seed and commits the sample.
- **Real dimensions.** The original "star schema" gave each attribute its own table with one row per trip. Each dimension now has one row per member, and distance and passenger count stay on the fact table.
- **Zones instead of coordinates.** TLC now publishes trip locations as taxi zones, so location joins to the official zone lookup, which brings in borough and airport flags.
- **Fairer comparisons.** Weekday demand uses trips per day, since January 2016 has five Fridays, Saturdays and Sundays but four of every other day.
- **New:** SQL questions, integrity checks, the Power BI model and report, and CI.

## Repository layout

```
data/            100,000-trip sample (gzipped CSV) and the taxi zone lookup
scripts/         make_sample.py: builds the sample from the TLC source files
star/            the star schema as CSV, written by the notebook and read by Power BI
powerbi/         Power BI project: semantic model (TMDL) and report (PBIR)
images/          charts and the report screenshot used in this README
tests/           integrity tests on star/
ci/              Best Practice Analyzer runner used by the workflow
```

## Data and licence

**Data:** NYC Taxi & Limousine Commission, [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), yellow taxi trips for January 2016, and the TLC taxi zone lookup. The sample here is a random 100,000 of the 10.8 million valid trips that month.

**Code:** MIT licence; see [LICENSE](LICENSE).
