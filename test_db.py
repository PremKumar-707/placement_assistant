import sys
import os
from sqlalchemy import text
sys.path.insert(0, r'c:\Users\LENOVO\Documents\prem\placement_assistant-\backend')

from app.database import Base, engine

# Print all table names from SQLAlchemy metadata
tables = [t.name for t in Base.metadata.sorted_tables]
print("Existing Database Tables (SQLAlchemy):")
if tables:
    for table in tables:
        print(f"  - {table}")
else:
    print("  (none found - metadata may be empty)")

# Also check if engine works and show MySQL tables directly
try:
    with engine.connect() as conn:
        result = conn.execute(text("SHOW TABLES"))
        mysql_tables = [row[0] for row in result]
        print("\nMySQL Tables directly:")
        if mysql_tables:
            for t in mysql_tables:
                print(f"  - {t}")
        else:
            print("  (none)")
except Exception as e:
    print(f"\nEngine connection error: {e}")
    print(f"Engine type: {type(engine).__name__}")