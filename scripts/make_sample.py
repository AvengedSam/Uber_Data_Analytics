#!/usr/bin/env python3
"""Build the 100,000-trip sample this project runs on from the official NYC TLC trip records.

Source files (NYC Taxi & Limousine Commission, public trip record data):
    https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2016-01.parquet   (about 151 MB)
    https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv

Usage:
    python scripts/make_sample.py <path to yellow_tripdata_2016-01.parquet> <path to taxi_zone_lookup.csv>

Keeps trips that make physical sense (pickup in January 2016, drop-off after pickup and within 3 hours,
1-6 passengers, distance above 0 and under 100 miles, positive fare), then draws a seeded random sample.
The same inputs and seed always produce the same file.
"""
import shutil
import sys
from pathlib import Path

import pandas as pd

SEED = 42
SAMPLE_SIZE = 100_000
COLUMNS = ["VendorID", "tpep_pickup_datetime", "tpep_dropoff_datetime", "passenger_count", "trip_distance",
           "RatecodeID", "store_and_fwd_flag", "PULocationID", "DOLocationID", "payment_type", "fare_amount",
           "extra", "mta_tax", "tip_amount", "tolls_amount", "improvement_surcharge", "total_amount"]


def main(parquet_path: str, zones_path: str) -> None:
    repo = Path(__file__).resolve().parent.parent
    trips = pd.read_parquet(parquet_path, columns=COLUMNS)
    duration = trips["tpep_dropoff_datetime"] - trips["tpep_pickup_datetime"]
    valid = (
        trips["tpep_pickup_datetime"].between("2016-01-01", "2016-02-01", inclusive="left")
        & (duration > pd.Timedelta(0)) & (duration <= pd.Timedelta(hours=3))
        & trips["passenger_count"].between(1, 6)
        & (trips["trip_distance"] > 0) & (trips["trip_distance"] < 100)
        & (trips["fare_amount"] > 0)
    )
    sample = (trips[valid].sample(n=SAMPLE_SIZE, random_state=SEED)
              .sort_values("tpep_pickup_datetime").reset_index(drop=True))
    sample.insert(0, "trip_id", range(1, len(sample) + 1))

    data = repo / "data"
    data.mkdir(exist_ok=True)
    sample.to_csv(data / "yellow_tripdata_2016-01_sample.csv.gz", index=False,
                  compression={"method": "gzip", "mtime": 0})
    shutil.copyfile(zones_path, data / "taxi_zone_lookup.csv")
    print(f"{len(trips):,} trips in the month, {valid.sum():,} valid, {len(sample):,} sampled")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
