"""Recreate a small, fictional dataset. No personal or real insurance data."""
import csv
import random
from pathlib import Path

rng = random.Random(42)
categories = {"Motor": (2500, 45000), "Home": (1000, 28000),
              "Travel": (500, 15000), "Personal Accident": (1500, 25000)}
provinces = ["Gauteng", "Limpopo", "Western Cape", "KwaZulu-Natal"]

with Path(__file__).with_name("claims.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["claim_id", "claim_date", "province", "category", "status", "claimed_rand"])
    for i in range(60):
        month = i // 20 + 1
        category = rng.choice(list(categories))
        minimum, maximum = categories[category]
        writer.writerow([f"CLM{i+1:03}", f"2026-{month:02}-{rng.randint(1, 28):02}",
                         rng.choice(provinces), category,
                         rng.choices(["Paid", "Rejected", "Pending"], weights=[6, 2, 2])[0],
                         rng.randrange(minimum, maximum + 1, 50)])
