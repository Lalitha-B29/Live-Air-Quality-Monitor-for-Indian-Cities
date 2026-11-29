"""Run every query in sql/analysis_queries.sql and print the results."""
import re
import sqlite3

import pandas as pd

from config import DB_FILE


def main(sql_file="sql/analysis_queries.sql"):
    text = open(sql_file).read()
    blocks = re.split(r"^-- name: ", text, flags=re.M)[1:]
    conn = sqlite3.connect(DB_FILE)
    pd.set_option("display.width", 120)
    for block in blocks:
        title, _, query = block.partition("\n")
        print(f"\n=== {title.strip()} ===")
        print(pd.read_sql_query(query, conn).to_string(index=False))
    conn.close()


if __name__ == "__main__":
    main()
