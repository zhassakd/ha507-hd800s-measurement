"""Download the public HD 800 S ear-simulator responses used in Section 4.11
from the AutoEq project (https://github.com/jaakkopasanen/AutoEq, MIT licence).
They are not redistributed in this repository. Usage: python ext_fr/fetch_autoeq.py"""
import os, urllib.parse, urllib.request

COMMIT = '7ae0f56d53074872b028649617a22bbb4232feb7'   # AutoEq commit the analysis was checked against (Dec. 2026)
BASE = 'https://raw.githubusercontent.com/jaakkopasanen/AutoEq/' + COMMIT + '/'
FILES = {
    'oratory1990 HD 800 S.csv': 'measurements/oratory1990/data/over-ear/Sennheiser HD 800 S.csv',
    'rtings 5128 HD 800 S.csv': 'measurements/rtings/data/over-ear/Bruel & Kjaer 5128/Sennheiser HD 800 S.csv',
    'Innerfidelity HD 800 S.csv': 'measurements/Innerfidelity/data/over-ear/Sennheiser HD 800 S.csv',
    'Innerfidelity HD 800 S 01067.csv': 'measurements/Innerfidelity/data/over-ear/Sennheiser HD 800 S (serial number 01067).csv',
    'Innerfidelity HD 800 S 01070.csv': 'measurements/Innerfidelity/data/over-ear/Sennheiser HD 800 S (serial number 01070).csv',
    'HypetheSonics HD 800 S.csv': 'measurements/HypetheSonics/data/over-ear/Sennheiser HD 800 S.csv',
    'kr0mka HD 800 S.csv': 'measurements/kr0mka/data/over-ear/Sennheiser HD 800 S.csv',
}
here = os.path.dirname(os.path.abspath(__file__))
for local, path in FILES.items():
    url = BASE + urllib.parse.quote(path)
    dst = os.path.join(here, local)
    print('fetch', path)
    urllib.request.urlretrieve(url, dst)
print('done')
