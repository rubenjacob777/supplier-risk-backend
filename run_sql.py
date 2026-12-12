import sys
from db import get_connection

if len(sys.argv) != 2:
    print("Usage: python run_sql.py <file.sql>")
    sys.exit(1)

with open(sys.argv[1]) as f:
    sql = f.read()

conn = get_connection()
cur = conn.cursor()
cur.execute(sql)
conn.commit()
cur.close()
conn.close()
print("Ran", sys.argv[1], "successfully")
