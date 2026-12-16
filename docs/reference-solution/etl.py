"""Reference CSV load. The caller owns the PostgreSQL transaction."""
import csv

from psycopg import sql


def load_raw(conn, data_dir):
    for table, filename in (("raw_bookings", "bookings.csv"), ("raw_parties", "parties.csv")):
        with (data_dir / filename).open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)
            column_list = sql.SQL(", ").join(map(sql.Identifier, next(reader)))
            copy_query = sql.SQL("COPY {} ({}) FROM STDIN").format(sql.Identifier(table), column_list)
            with conn.cursor().copy(copy_query) as copy:
                for row in reader:
                    copy.write_row(row)
