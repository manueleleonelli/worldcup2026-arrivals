"""Extract air arrivals by port of entry from the NTTO I-94 "Summary & Analysis" workbooks.

Usage: python3 parse_i94.py folder_with_xlsx_files data/i94_air_arrivals.csv

The workbooks (country-of-residence version) are published at https://www.trade.gov/i-94-arrivals-historical-data.
Table K gives, for one month, the visitors arriving by air at each main port of entry. The file written here holds
overseas residents plus Mexican residents, the two groups reported by port, for the airports used in the paper.
"""
import glob, os, re, sys
import openpyxl
import pandas as pd

PORT = {'New York, NY': 'JFK', 'Newark, NJ': 'EWR', 'Los Angeles, CA': 'LAX', 'San Francisco, CA': 'SFO', 'Miami, FL': 'MIA',
        'Ft. Lauderdale, FL': 'FLL', 'Atlanta, GA': 'ATL', 'Seattle, WA': 'SEA', 'Dallas, TX': 'DFW', 'Houston, TX': 'IAH',
        'Boston, MA': 'BOS', 'Philadelphia, PA': 'PHL', 'Chicago, IL': 'ORD', 'Washington, DC': 'IAD', 'Baltimore, MD': 'BWI',
        'Charlotte, NC': 'CLT', 'Detroit, MI': 'DTW', 'Minneapolis/St. Paul, MN': 'MSP', 'Denver, CO': 'DEN',
        'Salt Lake City, UT': 'SLC', 'Phoenix, AZ': 'PHX', 'Las Vegas, NV': 'LAS', 'San Diego, CA': 'SAN', 'Portland, OR': 'PDX',
        'Honolulu, HI': 'HNL', 'Orlando, FL': 'MCO', 'Tampa, FL': 'TPA'}

def number(x):
    return float(x) if isinstance(x, (int, float)) else 0.0

rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*SummaryAnalysis_COR_*.xlsx'))):
    ws = openpyxl.load_workbook(f, data_only=True)['Table K']
    r = list(ws.iter_rows(values_only=True))
    assert 'Air Mode' in r[1][0], f
    month = pd.to_datetime(r[2][0], format='%B %Y')
    k = next(i for i, x in enumerate(r) if x[0] == 'Port of Entry')
    head = [re.sub(r'\s+', ' ', str(x)) for x in r[k]]
    io, im = head.index('Total Overseas'), next(i for i, h in enumerate(head) if h.startswith('Mexico'))
    for x in r[k + 1:]:
        port = re.sub(r'\s+', ' ', str(x[0] or '')).strip()
        if port in PORT:
            rows.append({'airport': PORT[port], 'month': month.strftime('%Y-%m'), 'overseas': int(number(x[io])), 'mexico': int(number(x[im]))})
d = pd.DataFrame(rows).sort_values(['month', 'airport'])
d['i94'] = d.overseas + d.mexico
d.to_csv(sys.argv[2], index=False)
print(len(d), 'rows,', d.airport.nunique(), 'airports,', sorted(d.month.unique()))
