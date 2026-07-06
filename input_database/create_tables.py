import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

try:
    with open("schema.sql", "r") as f:
        schema_sql = f.read()

    conn = psycopg2.connect(os.getenv("NEON_DB_URL"))
    cur = conn.cursor()
    cur.execute(schema_sql)
    conn.commit()

    print("✅ All tables created successfully!")

    cur.close()
    conn.close()
except Exception as e:
    print("❌ Failed:")
    print(e)