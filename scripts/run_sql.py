import sys
import time
from pathlib import Path

from olist_pipeline.config import CATALOG, get_spark

QUERY_KEYWORDS = ("SELECT", "WITH", "SHOW", "DESCRIBE")


def split_statements(text: str) -> list[tuple[str, str]]:
    """Return (label, statement) pairs.

    A statement ends with ';' at the end of a line. The label is the first
    comment line directly above it, otherwise the first line of the statement.
    """
    result: list[tuple[str, str]] = []
    comments: list[str] = []
    current: list[str] = []

    def finish() -> None:
        nonlocal current, comments
        statement = "\n".join(current).strip().rstrip(";").strip()
        if statement:
            label = comments[0] if comments else statement.splitlines()[0]
            result.append((label[:80], statement))
        current, comments = [], []

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            if not current:
                comments.append(stripped.lstrip("-").strip())
            continue
        if not stripped:
            if not current:
                comments = []
            continue
        current.append(line)
        if stripped.endswith(";"):
            finish()

    if current:  # last statement without a closing ';'
        finish()
    return result


def returns_rows(statement: str) -> bool:
    return statement.lstrip("( \n").upper().startswith(QUERY_KEYWORDS)


def main(path: str) -> None:
    spark = get_spark()
    statements = split_statements(Path(path).read_text(encoding="utf-8"))
    for i, (label, statement) in enumerate(statements, start=1):
        print(f"[{i}/{len(statements)}] {label}", flush=True)
        start = time.perf_counter()
        try:
            result = spark.sql(statement.replace("{catalog}", CATALOG))
            if returns_rows(statement):
                result.show(n=100, truncate=False)
        except Exception as exc:
            sys.exit(f"Statement {i} failed: {label}\n{exc}")
        print(f"    done in {time.perf_counter() - start:.1f}s", flush=True)
    print("Done.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python scripts/run_sql.py <path-to-sql-file>")
    main(sys.argv[1])