from pathlib import Path

import duckdb

# Resolve paths relative to the repo so the script runs on any machine.
DATA_DIR = (Path(__file__).resolve().parent.parent / "data").as_posix()

duckdb.install_extension("ducklake")
duckdb.load_extension("ducklake")

con = duckdb.connect(":memory:")

con.execute(
    f"ATTACH 'ducklake:{DATA_DIR}/catalog.ducklake' AS my_lake "
    f"(DATA_PATH '{DATA_DIR}/catalog_data/')"
)
con.execute("USE my_lake")

con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
con.execute("CREATE SCHEMA IF NOT EXISTS silver")
con.execute("CREATE SCHEMA IF NOT EXISTS gold")

SOURCES = {
    "people": "core_demographics/people.csv",
    "regions": "political_geography/regions.csv",
    "region_biome": "political_geography/region_biome.csv",
    "faction_distribution": "political_geography/faction_distribution.csv",
    "households": "core_demographics/households.csv",
}

for table, rel_path in SOURCES.items():
    con.execute(
        f"CREATE TABLE IF NOT EXISTS bronze.{table} AS "
        f"SELECT * FROM '{DATA_DIR}/{rel_path}'"
    )

for table in ["people", "regions", "region_biome", "faction_distribution"]:
    print(con.execute(f"SELECT * FROM bronze.{table} LIMIT 5").df())
