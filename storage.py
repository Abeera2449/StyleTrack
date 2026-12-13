"""CSV and target file storage."""
import csv
from datetime import date
from pathlib import Path
from backend import PRODUCTS

DATA_DIR = Path(__file__).resolve().parent / "data"
SALES_FILE = DATA_DIR / "sales.csv"
TARGET_FILE = DATA_DIR / "target.txt"
FIELDS = ["date", "product", "quantity", "cost", "price"]

def load_records():
    records = []
    try:
        with open(SALES_FILE, newline='', encoding='utf-8') as file:
            for row in csv.DictReader(file):
                date.fromisoformat(row['date'])
                if row['product'] not in PRODUCTS:
                    raise ValueError('Unknown product in CSV')
                for field in ('quantity', 'cost', 'price'):
                    row[field] = int(row[field])
                if row['quantity'] <= 0 or min(row['cost'], row['price']) < 0:
                    raise ValueError('Invalid values in CSV')
                records.append(row)
    except FileNotFoundError:
        pass
    return records


def save_records(records):
    DATA_DIR.mkdir(exist_ok=True)
    with open(SALES_FILE, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def load_target():
    try:
        with open(TARGET_FILE, encoding='utf-8') as file:
            value = int(file.read())
            if value <= 0:
                raise ValueError('Target must be positive')
            return value
    except FileNotFoundError:
        return 50000


def save_target(value):
    DATA_DIR.mkdir(exist_ok=True)
    with open(TARGET_FILE, 'w', encoding='utf-8') as file:
        file.write(str(value))


