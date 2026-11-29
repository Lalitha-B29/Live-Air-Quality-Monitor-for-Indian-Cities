"""India AQI Live Monitor - run the full pipeline.

  python run_pipeline.py            # live data from the API (needs internet)
  python run_pipeline.py --demo     # synthetic data, to test the pipeline offline
  python run_pipeline.py --report   # also print the SQL analysis results
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

import clean_load
import demo_data
import fetch_data
import run_queries


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--demo", action="store_true", help="use synthetic data instead of the live API")
    p.add_argument("--report", action="store_true", help="print SQL analysis after loading")
    args = p.parse_args()

    raw = demo_data.generate() if args.demo else fetch_data.fetch_all()
    clean_load.load(clean_load.clean(raw))
    if args.report:
        run_queries.main()


if __name__ == "__main__":
    main()
