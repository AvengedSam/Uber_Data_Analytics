# NYC taxi trips: star schema, SQL and Power BI

I took 100,000 yellow taxi trips from New York's official trip records for January 2016, turned them into a star schema in Python, answered a set of questions in SQL, and built a Power BI report on top.

The repo is still called `Uber_Data_Analytics` because that's what I named it in 2023. The data was always NYC yellow taxis, not Uber.

![Power BI report: overview page](images/05-report-overview.png)

## What the data shows

1. Manhattan is where the business is: 91.3% of pickups. Queens has only 5.7% of trips but 15.6% of the revenue, because a Queens pickup is usually an airport run ($42.63 and 11 miles on average).
2. Airport trips are 6.3% of trips and 20.3% of revenue. They average $50.02 against $13.17 for everything else.
3. Pickups peak at 18:00 and are lowest at 05:00, when cabs also move fastest (23 mph). The slowest hour is 08:00 at 11.1 mph.
4. Card trips tip 20.4% of the fare. Cash trips show 0%, but that's because the meter doesn't record cash tips, so any tipping analysis has to use card trips only.
5. The blizzard on 23 January nearly stopped the city. The sample has 721 trips that day against about 3,700 on a normal Saturday, and demand took until the 27th to recover.
6. The busiest pickup zones are all in Manhattan (Upper East Side and Midtown). By revenue, JFK and LaGuardia come first.

| | |
|---|---|
| ![Trips by borough](images/01-trips-by-borough.png) | ![Demand and speed by hour](images/02-demand-and-speed-by-hour.png) |
| ![Top pickup zones](images/03-top-pickup-zones.png) | ![Trips per day](images/04-trips-per-day.png) |

## The model

One fact table at trip level and six dimensions. The location dimension is used twice, once for pickup and once for drop-off.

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
| `dim_rate_code` | TLC rate code | 7 | standard, JFK, Newark, negotiated and so on |
| `dim_payment_type` | payment type | 6 | credit card, cash, no charge, dispute and so on |
| `dim_vendor` | meter vendor | 2 | the two technology providers |

The notebook checks that every foreign key resolves and that all 100,000 trips and $1,549,717.76 come through the build unchanged. Then it writes the tables to SQLite and to `star/*.csv` and answers the questions above in SQL.

## Power BI

`powerbi/NYC Taxi Trips.pbip` is a Power BI project (TMDL model, PBIR report) built on the same star tables. It has four pages, Overview, When, Where and Money, with a page navigator in the sidebar and three slicers (day of week, part of day, payment type) that stay in sync across pages.

A few things in the model I'd point out:

- Pickup location is the active relationship and drop-off location is inactive. The Drop-off Trips measure switches it on with `USERELATIONSHIP`, which is how the borough table shows pickups and drop-offs side by side.
- Airport trips filter the two location key columns with `KEEPFILTERS`, so they combine with any slicer instead of overriding it.
- Card tip % only looks at card payments, and average speed is total miles over total hours, so a long trip counts for as long as it lasted.
- A `DataRoot` parameter points at `star/` on GitHub, so the report refreshes with no gateway. To work offline, run `python -m http.server 8765 --directory star` and set `DataRoot` to `http://localhost:8765/`.

The design is navy and amber only, with amber always marking the point of a chart (the blizzard day, weekends, the airports, the JFK flat fare).

| When | Where | Money |
|---|---|---|
| ![When page](images/06-report-when.png) | ![Where page](images/07-report-where.png) | ![Money page](images/08-report-money.png) |

Every push runs unit tests on the star CSVs (keys, grain, totals) and Microsoft's Best Practice Analyzer rules on the model in GitHub Actions.

## Run it

```
pip install -r requirements.txt
jupyter notebook nyc_taxi_star_schema.ipynb
```

The notebook reads the sample already committed in `data/`. To rebuild the sample from the source files, download the two TLC files listed in [`scripts/make_sample.py`](scripts/make_sample.py) and run:

```
python scripts/make_sample.py yellow_tripdata_2016-01.parquet taxi_zone_lookup.csv
```

The sample is seeded, so the same inputs always give the same 100,000 trips. Open the `.pbip` in Power BI Desktop to explore the report.

## What I changed in 2026

This is a rebuild of my 2023 project. The old version only committed a 1 KB pivot of its source data, so nobody could rerun it. Now the project samples the official TLC records with a fixed seed and commits the sample.

The old "star schema" also gave each attribute its own table with one row per trip, which isn't really a star. Now each dimension has one row per member, and distance and passenger count stay on the fact table. Locations join to the official taxi zone lookup (TLC publishes zones now, not coordinates), which brings in boroughs and airport flags for free.

I also fixed the weekday comparison. January 2016 has five Fridays, Saturdays and Sundays and four of every other day, so the old weekday totals favoured the weekend. The charts now use trips per day. The SQL questions, integrity checks, Power BI model and CI are all new.

## Repository layout

```
data/            100,000-trip sample (gzipped CSV) and the taxi zone lookup
scripts/         make_sample.py, which builds the sample from the TLC source files
star/            the star schema as CSV, written by the notebook and read by Power BI
powerbi/         Power BI project: semantic model (TMDL) and report (PBIR)
images/          charts and report screenshots used in this README
tests/           integrity tests on star/
ci/              Best Practice Analyzer runner used by the workflow
```

## Data and licence

Data: NYC Taxi & Limousine Commission, [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), yellow taxi trips for January 2016, plus the TLC taxi zone lookup. The sample is a random 100,000 of the 10.8 million valid trips that month.

Code: MIT, see [LICENSE](LICENSE).
