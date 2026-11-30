"""Integrity checks on the committed star-schema CSVs that the Power BI model reads.

Standard library only, so CI needs no installs: python -m unittest discover -s tests -v
"""
import csv
import unittest
from decimal import Decimal
from pathlib import Path

STAR = Path(__file__).resolve().parent.parent / "star"


def read(name):
    with open(STAR / f"{name}.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class StarSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fact = read("fact_trip")
        cls.dims = {name: read(name) for name in
                    ("dim_date", "dim_hour", "dim_location", "dim_rate_code", "dim_payment_type", "dim_vendor")}

    def keys(self, dim, column):
        return {row[column] for row in self.dims[dim]}

    def test_fact_has_the_sample_size_and_unique_trip_ids(self):
        self.assertEqual(len(self.fact), 100_000)
        self.assertEqual(len({row["trip_id"] for row in self.fact}), 100_000)

    def test_dimension_keys_are_unique(self):
        for dim, column in [("dim_date", "date_key"), ("dim_hour", "hour"), ("dim_location", "location_id"),
                            ("dim_rate_code", "rate_code_id"), ("dim_payment_type", "payment_type_id"),
                            ("dim_vendor", "vendor_id")]:
            with self.subTest(dim=dim):
                values = [row[column] for row in self.dims[dim]]
                self.assertEqual(len(values), len(set(values)))

    def test_every_foreign_key_resolves(self):
        checks = [("date_key", "dim_date", "date_key"), ("pickup_hour", "dim_hour", "hour"),
                  ("pickup_location_id", "dim_location", "location_id"),
                  ("dropoff_location_id", "dim_location", "location_id"),
                  ("rate_code_id", "dim_rate_code", "rate_code_id"),
                  ("payment_type_id", "dim_payment_type", "payment_type_id"), ("vendor_id", "dim_vendor", "vendor_id")]
        for fact_column, dim, dim_column in checks:
            with self.subTest(key=fact_column):
                orphans = {row[fact_column] for row in self.fact} - self.keys(dim, dim_column)
                self.assertFalse(orphans, f"{fact_column} values missing from {dim}: {sorted(orphans)[:5]}")

    def test_dimensions_cover_the_month_and_the_day(self):
        self.assertEqual(len(self.dims["dim_date"]), 31)
        self.assertEqual(sorted(int(row["hour"]) for row in self.dims["dim_hour"]), list(range(24)))

    def test_part_of_day_sort_order_is_one_number_per_part(self):
        pairs = {(row["part_of_day"], row["part_of_day_order"]) for row in self.dims["dim_hour"]}
        self.assertEqual(len(pairs), len({part for part, _ in pairs}))

    def test_revenue_matches_the_notebook(self):
        total = sum(Decimal(row["total_amount"]) for row in self.fact)
        self.assertEqual(total, Decimal("1549717.76"))


if __name__ == "__main__":
    unittest.main()
