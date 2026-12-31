"""Run from project root. Keep every fifth customer ID, including cancellation lines."""
from zipfile import ZipFile
from pathlib import Path
from urllib.request import urlretrieve
import csv
from openpyxl import load_workbook

if not Path('retail.zip').exists():
    urlretrieve('https://archive.ics.uci.edu/static/public/352/online+retail.zip', 'retail.zip')
with ZipFile('retail.zip') as archive:
    archive.extract('Online Retail.xlsx')
rows = load_workbook('Online Retail.xlsx', read_only=True, data_only=True).active.values
with open('data/retail_raw.csv', 'w', newline='', encoding='utf8') as f:
    writer = csv.writer(f)
    writer.writerow(next(rows))
    for row in rows:
        if row[6] and int(row[6]) % 5 == 0:
            writer.writerow(row)
