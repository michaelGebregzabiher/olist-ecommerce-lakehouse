import sys
from pathlib import Path

from olist_pipeline.config import get_spark


def split_statements(text: str) -> list[str]:
    """Remove comment lines and split on semicolons (simple, no ';' inside strings)."""
    lines = [line for line in text.splitlines() if not line.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main(path: str) -> None:
    spark = get_spark()
    statements = split_statements(Path(path).read_text(encoding="utf-8"))
    for i, statement in enumerate(statements, start=1):
        print(f"[{i}/{len(statements)}] {statement.splitlines()[0][:80]}")
        spark.sql(statement)
    print("Done.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/run_sql.py <path-to-sql-file>")
    main(sys.argv[1])