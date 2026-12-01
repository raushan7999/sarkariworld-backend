"""One-off copy of the `sarkariworld` Postgres database into MySQL.

    SOURCE_DATABASE_URL=postgresql://user:pass@localhost:5432/sarkariworld \\
    TARGET_DATABASE_URL=mysql://user:pass@127.0.0.1:3306/sarkari_world \\
    .venv/bin/python -m src.scripts.migrate_pg_to_mysql

Re-runnable: every table it creates in the target is dropped first. The
source is only ever read.

The four tables the API uses (Article, User, Bookmark, WebUrl) get the
hand-written DDL in `migrations/mysql/0000_initial_schema.sql`. Every other
table in the source is carried over with a DDL generated from the Postgres
catalog: same columns and nullability, primary and unique keys, plain btree
indexes and foreign keys. Partial, expression and GIN indexes, CHECK
constraints and triggers on those tables are not ported; the script lists
what it skipped.

Conversions: timestamptz -> DATETIME in IST wall-clock, jsonb/json and arrays
-> JSON, enums -> inline ENUM, uuid -> CHAR(36), boolean -> TINYINT(1).
Sequences carry over as AUTO_INCREMENT at the sequence's position, not
max(id)+1, so an id that was handed out and deleted is never reused.

After the copy, every row of every table is read back and compared field by
field against the source. The script exits non-zero on any mismatch.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse
from uuid import UUID

import asyncmy
import asyncpg

IST = timezone(timedelta(hours=5, minutes=30))
CORE_TABLES = ("Article", "User", "Bookmark", "WebUrl")
SCHEMA_FILE = (
    Path(__file__).resolve().parents[2] / "migrations/mysql/0000_initial_schema.sql"
)
BATCH = 500

skipped: list[str] = []


def q(name: str) -> str:
    return "`" + name.replace("`", "``") + "`"


def sql_str(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "''") + "'"


# --- Source catalog ----------------------------------------------------------


async def load_catalog(pg: asyncpg.Connection) -> dict[str, Any]:
    tables = [
        r["tablename"]
        for r in await pg.fetch(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1"
        )
    ]
    columns = await pg.fetch("""
        SELECT c.table_name, c.column_name, c.ordinal_position, c.data_type,
               c.udt_name, c.character_maximum_length, c.numeric_precision,
               c.numeric_scale, c.datetime_precision, c.is_nullable,
               c.column_default, c.is_generated, c.is_identity,
               t.typtype::text AS typtype, et.typname AS elem_type
        FROM information_schema.columns c
        JOIN pg_type t ON t.typname = c.udt_name
        LEFT JOIN pg_type et ON et.oid = t.typelem AND t.typcategory = 'A'
        WHERE c.table_schema = 'public'
        ORDER BY c.table_name, c.ordinal_position
    """)
    enums: dict[str, list[str]] = {}
    for r in await pg.fetch("""
        SELECT t.typname, e.enumlabel FROM pg_enum e
        JOIN pg_type t ON t.oid = e.enumtypid ORDER BY t.typname, e.enumsortorder
    """):
        enums.setdefault(r["typname"], []).append(r["enumlabel"])
    indexes = await pg.fetch("""
        SELECT tc.relname AS table_name, ic.relname AS index_name,
               i.indisunique, i.indisprimary,
               i.indexprs IS NOT NULL AS has_expr, i.indpred IS NOT NULL AS partial,
               am.amname,
               ARRAY(SELECT a.attname FROM unnest(i.indkey) WITH ORDINALITY k(n, o)
                     JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = k.n
                     ORDER BY k.o) AS cols
        FROM pg_index i
        JOIN pg_class tc ON tc.oid = i.indrelid
        JOIN pg_class ic ON ic.oid = i.indexrelid
        JOIN pg_namespace n ON n.oid = tc.relnamespace
        JOIN pg_am am ON am.oid = ic.relam
        WHERE n.nspname = 'public'
        ORDER BY 1, 2
    """)
    fks = await pg.fetch("""
        SELECT c.conname, tc.relname AS table_name, rc.relname AS ref_table,
               c.confdeltype::text AS confdeltype, c.confupdtype::text AS confupdtype,
               ARRAY(SELECT a.attname FROM unnest(c.conkey) WITH ORDINALITY k(n, o)
                     JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.n
                     ORDER BY k.o) AS cols,
               ARRAY(SELECT a.attname FROM unnest(c.confkey) WITH ORDINALITY k(n, o)
                     JOIN pg_attribute a ON a.attrelid = c.confrelid AND a.attnum = k.n
                     ORDER BY k.o) AS ref_cols
        FROM pg_constraint c
        JOIN pg_class tc ON tc.oid = c.conrelid
        JOIN pg_class rc ON rc.oid = c.confrelid
        JOIN pg_namespace n ON n.oid = tc.relnamespace
        WHERE c.contype = 'f' AND n.nspname = 'public'
    """)
    checks = await pg.fetch("""
        SELECT tc.relname AS table_name, c.conname FROM pg_constraint c
        JOIN pg_class tc ON tc.oid = c.conrelid
        JOIN pg_namespace n ON n.oid = tc.relnamespace
        WHERE c.contype = 'c' AND n.nspname = 'public'
    """)
    by_table: dict[str, list[Any]] = {}
    for col in columns:
        by_table.setdefault(col["table_name"], []).append(col)
    return {
        "tables": tables,
        "columns": by_table,
        "enums": enums,
        "indexes": indexes,
        "fks": fks,
        "checks": checks,
    }


async def text_max_lengths(
    pg: asyncpg.Connection, table: str, cols: list[str]
) -> dict[str, int]:
    if not cols:
        return {}
    exprs = ", ".join(f'COALESCE(MAX(length("{c}")), 0) AS "{c}"' for c in cols)
    row = await pg.fetchrow(f'SELECT {exprs} FROM "{table}"')
    return dict(row) if row else {}


# --- Generic DDL -------------------------------------------------------------


def mysql_type(
    col: Any, enums: dict[str, list[str]], indexed: bool, maxlen: int
) -> str:
    udt, typtype = col["udt_name"], col["typtype"]
    if typtype == "e":
        return "ENUM(" + ",".join(sql_str(v) for v in enums[udt]) + ")"
    if col["data_type"] == "ARRAY" or udt in ("json", "jsonb"):
        return "JSON"
    if udt in ("text", "varchar"):
        length = col["character_maximum_length"]
        if indexed:
            # 700 chars x 4 bytes leaves room under InnoDB's 3072-byte key
            # limit for the other columns of a composite index.
            cap = 700 if maxlen > 255 else 255
            return f"VARCHAR({min(length, cap) if length else cap})"
        if length and length <= 16383:
            return f"VARCHAR({length})"
        return "LONGTEXT"
    simple = {
        "int2": "SMALLINT",
        "int4": "INT",
        "int8": "BIGINT",
        "bool": "TINYINT(1)",
        "uuid": "CHAR(36)",
        "date": "DATE",
        "float4": "FLOAT",
        "float8": "DOUBLE",
        "bytea": "LONGBLOB",
    }
    if udt in simple:
        return simple[udt]
    if udt == "bpchar":
        return f"CHAR({col['character_maximum_length'] or 1})"
    if udt == "numeric":
        if col["numeric_precision"]:
            return f"DECIMAL({col['numeric_precision']},{col['numeric_scale'] or 0})"
        return "DECIMAL(38,10)"
    if udt in ("timestamp", "timestamptz"):
        precision = col["datetime_precision"]
        return f"DATETIME({6 if precision is None else min(precision, 6)})"
    raise ValueError(
        f"no MySQL type for {col['table_name']}.{col['column_name']} ({udt})"
    )


def mysql_default(col: Any, mtype: str) -> str | None:
    raw = col["column_default"]
    if raw is None:
        return None
    if raw.startswith("nextval("):
        return None  # handled as AUTO_INCREMENT
    lowered = raw.lower()
    if lowered in (
        "now()",
        "current_timestamp",
        "clock_timestamp()",
    ) or lowered.startswith("current_timestamp"):
        precision = re.search(r"DATETIME\((\d)\)", mtype)
        return f"CURRENT_TIMESTAMP({precision.group(1) if precision else 0})"
    interval = re.fullmatch(r"\(current_date - '(\d+) days'::interval\)", lowered)
    if interval:
        return f"(CURRENT_DATE - INTERVAL {interval.group(1)} DAY)"
    if lowered == "gen_random_uuid()":
        return "(UUID())"
    if lowered in ("true", "false"):
        return "1" if lowered == "true" else "0"
    if re.fullmatch(r"-?\d+(\.\d+)?", raw):
        return str(raw)
    literal = re.fullmatch(r"'((?:[^']|'')*)'(::[\w\" \[\]]+)*", raw)
    if literal:
        value = literal.group(1).replace("''", "'")
        if mtype == "JSON":
            if (value in ("{}", "[]") and col["data_type"] == "ARRAY") or value == "[]":
                return "(JSON_ARRAY())"
            if value == "{}":
                return "(JSON_OBJECT())"
            return f"(CAST({sql_str(value)} AS JSON))"
        if mtype in ("LONGTEXT",):
            return f"({sql_str(value)})"
        return sql_str(value)
    skipped.append(f"default {col['table_name']}.{col['column_name']} = {raw}")
    return None


async def generic_ddl(
    pg: asyncpg.Connection, table: str, cat: dict[str, Any]
) -> tuple[str, list[str]]:
    cols = [c for c in cat["columns"][table] if c["udt_name"] != "tsvector"]
    table_indexes = [i for i in cat["indexes"] if i["table_name"] == table]
    indexed_cols = {
        c
        for i in table_indexes
        if not i["has_expr"] and i["amname"] == "btree"
        for c in i["cols"]
    }
    for fk in cat["fks"]:
        if fk["table_name"] == table:
            indexed_cols.update(fk["cols"])
        if fk["ref_table"] == table:
            indexed_cols.update(fk["ref_cols"])
    text_cols = [c["column_name"] for c in cols if c["udt_name"] in ("text", "varchar")]
    maxlens = await text_max_lengths(pg, table, text_cols)

    lines: list[str] = []
    for col in cols:
        name = col["column_name"]
        if col["is_generated"] == "ALWAYS":
            skipped.append(f"generated column {table}.{name} (dropped)")
            continue
        mtype = mysql_type(
            col, cat["enums"], name in indexed_cols, maxlens.get(name, 0)
        )
        parts = [q(name), mtype]
        parts.append("NULL" if col["is_nullable"] == "YES" else "NOT NULL")
        auto = (col["column_default"] or "").startswith("nextval(") or col[
            "is_identity"
        ] == "YES"
        if auto:
            parts.append("AUTO_INCREMENT")
        else:
            default = mysql_default(col, mtype)
            if default is not None:
                parts.append(f"DEFAULT {default}")
        lines.append("    " + " ".join(parts))

    index_lines: list[str] = []
    for index in table_indexes:
        cols_sql = ", ".join(q(c) for c in index["cols"])
        if index["indisprimary"]:
            index_lines.append(f"    PRIMARY KEY ({cols_sql})")
            continue
        if index["has_expr"] or index["amname"] != "btree":
            skipped.append(
                f"index {table}.{index['index_name']} ({index['amname']}, expression)"
            )
            continue
        unique = index["indisunique"] and not index["partial"]
        if index["partial"]:
            skipped.append(
                f"partial predicate of {table}.{index['index_name']}"
                " (kept as plain index)"
            )
        kind = "UNIQUE KEY" if unique else "KEY"
        index_lines.append(f"    {kind} {q(index['index_name'][:64])} ({cols_sql})")

    for check in cat["checks"]:
        if check["table_name"] == table:
            skipped.append(f"check constraint {table}.{check['conname']}")

    body = ",\n".join(lines + index_lines)
    ddl = (
        f"CREATE TABLE {q(table)} (\n{body}\n) ENGINE=InnoDB "
        "DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci"
    )
    return ddl, [c["column_name"] for c in cols if c["is_generated"] != "ALWAYS"]


def fk_ddl(fk: Any) -> str:
    actions = {
        "a": "NO ACTION",
        "r": "RESTRICT",
        "c": "CASCADE",
        "n": "SET NULL",
        "d": "SET DEFAULT",
    }
    cols = ", ".join(q(c) for c in fk["cols"])
    ref_cols = ", ".join(q(c) for c in fk["ref_cols"])
    return (
        f"ALTER TABLE {q(fk['table_name'])} ADD CONSTRAINT {q(fk['conname'][:64])} "
        f"FOREIGN KEY ({cols}) REFERENCES {q(fk['ref_table'])} ({ref_cols}) "
        f"ON DELETE {actions[fk['confdeltype']]} ON UPDATE {actions[fk['confupdtype']]}"
    )


# --- Data --------------------------------------------------------------------


def convert(value: Any, col: Any) -> Any:
    """A Postgres value as the MySQL driver should bind it."""
    if value is None:
        return None
    udt = col["udt_name"]
    if col["data_type"] == "ARRAY":
        return json.dumps(value, ensure_ascii=False)
    if udt in ("json", "jsonb"):
        return value  # asyncpg hands json back as text already
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            return value.astimezone(IST).replace(tzinfo=None)
        return value
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, bool):
        return int(value)
    return value


def comparable(value: Any, col: Any) -> Any:
    """Normalise a converted source value or a MySQL value for comparison."""
    if value is None:
        return None
    udt = col["udt_name"]
    if col["data_type"] == "ARRAY" or udt in ("json", "jsonb"):
        return json.loads(value) if isinstance(value, (str, bytes)) else value
    if udt == "bpchar":
        return str(value).rstrip(" ")
    if udt == "bool":
        return int(value)
    if isinstance(value, datetime):
        # DATETIME(3) rounds to the millisecond, as Postgres timestamp(3) did;
        # compare at the column's own precision.
        precision = col["datetime_precision"]
        precision = 6 if precision is None else min(precision, 6)
        step = 10 ** (6 - precision)
        micro = round(value.microsecond / step) * step
        return value.replace(microsecond=0) + timedelta(microseconds=micro)
    if isinstance(value, (Decimal, float)):
        return Decimal(str(value))
    if isinstance(value, (date, int, str)):
        return value
    return value


async def copy_table(
    pg: asyncpg.Connection, my: Any, table: str, cols: list[Any]
) -> int:
    names = [c["column_name"] for c in cols]
    select_list = ", ".join(f'"{n}"' for n in names)
    rows = await pg.fetch(f'SELECT {select_list} FROM "{table}"')
    insert = (
        f"INSERT INTO {q(table)} ({', '.join(q(n) for n in names)}) "
        f"VALUES ({', '.join(['%s'] * len(names))})"
    )
    async with my.cursor() as cursor:
        for start in range(0, len(rows), BATCH):
            batch = [
                tuple(convert(row[i], col) for i, col in enumerate(cols))
                for row in rows[start : start + BATCH]
            ]
            await cursor.executemany(insert, batch)
    return len(rows)


async def verify_table(
    pg: asyncpg.Connection, my: Any, table: str, cols: list[Any], key: list[str]
) -> list[str]:
    names = [c["column_name"] for c in cols]
    source = await pg.fetch(f'SELECT {select_order(names)} FROM "{table}"')
    async with my.cursor() as cursor:
        await cursor.execute(f"SELECT {', '.join(q(n) for n in names)} FROM {q(table)}")
        target = await cursor.fetchall()
    problems: list[str] = []
    if len(source) != len(target):
        problems.append(
            f"{table}: {len(source)} rows in Postgres, {len(target)} in MySQL"
        )
        return problems
    # Match rows by primary key (or by the whole row when there is none):
    # the two databases need not sort text keys the same way.
    key_idx = [names.index(k) for k in key] if key else list(range(len(names)))

    def row_key(row: Any, converted: bool) -> tuple[Any, ...]:
        return tuple(
            repr(comparable(convert(row[i], cols[i]) if converted else row[i], cols[i]))
            for i in key_idx
        )

    target_by_key = {row_key(row, False): row for row in target}
    for src_row in source:
        dst_row = target_by_key.get(row_key(src_row, True))
        if dst_row is None:
            problems.append(f"{table}: row {row_key(src_row, True)} missing in MySQL")
            continue
        for i, col in enumerate(cols):
            expected = comparable(convert(src_row[i], col), col)
            actual = comparable(dst_row[i], col)
            if expected != actual:
                problems.append(
                    f"{table}{row_key(src_row, True)}.{col['column_name']}: "
                    f"{expected!r:.80} != {actual!r:.80}"
                )
                if len(problems) > 20:
                    return problems
    return problems


def select_order(names: list[str]) -> str:
    return ", ".join(f'"{n}"' for n in names)


# --- Main --------------------------------------------------------------------


def mysql_kwargs(url: str) -> dict[str, Any]:
    parsed = urlparse(url)
    return {
        "host": parsed.hostname or "127.0.0.1",
        "port": parsed.port or 3306,
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "db": parsed.path.lstrip("/"),
        "charset": "utf8mb4",
        "autocommit": False,
    }


async def main() -> int:
    source_url = os.environ["SOURCE_DATABASE_URL"]
    target_url = os.environ["TARGET_DATABASE_URL"]

    pg = await asyncpg.connect(source_url, server_settings={"timezone": "Asia/Kolkata"})
    my = await asyncmy.connect(**mysql_kwargs(target_url))
    try:
        # A repeatable-read snapshot, so the copy and the verification see the
        # same rows even if the live API writes during the run.
        await pg.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        cat = await load_catalog(pg)
        tables: list[str] = cat["tables"]

        async with my.cursor() as cursor:
            await cursor.execute("SET time_zone = '+05:30'")
            await cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            await cursor.execute("SET sql_notes = 0")
            for table in tables:
                await cursor.execute(f"DROP TABLE IF EXISTS {q(table)}")
            schema_sql = SCHEMA_FILE.read_text()
            for statement in re.split(r";\s*\n", re.sub(r"(?m)^--.*$", "", schema_sql)):
                if statement.strip():
                    await cursor.execute(statement)
            for table in tables:
                if table in CORE_TABLES:
                    continue
                ddl, _ = await generic_ddl(pg, table, cat)
                await cursor.execute(ddl)
        await my.commit()

        copy_cols = {
            table: [
                c
                for c in cat["columns"][table]
                if c["is_generated"] != "ALWAYS" and c["udt_name"] != "tsvector"
            ]
            for table in tables
        }

        counts: dict[str, int] = {}
        for table in tables:
            counts[table] = await copy_table(pg, my, table, copy_cols[table])
        await my.commit()

        # AUTO_INCREMENT from each sequence's position.
        async with my.cursor() as cursor:
            for table in tables:
                for col in copy_cols[table]:
                    if (
                        not (col["column_default"] or "").startswith("nextval(")
                        and col["is_identity"] != "YES"
                    ):
                        continue
                    seq = await pg.fetchval(
                        "SELECT pg_get_serial_sequence($1, $2)",
                        f'"{table}"',
                        col["column_name"],
                    )
                    position = 0
                    if seq:
                        row = await pg.fetchrow(
                            f"SELECT last_value, is_called FROM {seq}"
                        )
                        position = (
                            row["last_value"]
                            if row["is_called"]
                            else row["last_value"] - 1
                        )
                    max_id = await pg.fetchval(
                        f'SELECT COALESCE(MAX("{col["column_name"]}"), 0) '
                        f'FROM "{table}"'
                    )
                    next_id = max(position, max_id) + 1
                    await cursor.execute(
                        f"ALTER TABLE {q(table)} AUTO_INCREMENT = {int(next_id)}"
                    )

            # Foreign keys, checked against the copied data.
            await cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
            for fk in cat["fks"]:
                try:
                    await cursor.execute(fk_ddl(fk))
                except Exception as exc:
                    skipped.append(
                        f"foreign key {fk['table_name']}.{fk['conname']}: {exc}"
                    )
        await my.commit()

        # Verify.
        primary_keys = {
            i["table_name"]: list(i["cols"])
            for i in cat["indexes"]
            if i["indisprimary"]
        }
        problems: list[str] = []
        for table in tables:
            problems += await verify_table(
                pg, my, table, copy_cols[table], primary_keys.get(table, [])
            )

        width = max(len(t) for t in tables)
        for table in tables:
            print(f"  {table:<{width}}  {counts[table]:>6} rows")
        print(f"  {'TOTAL':<{width}}  {sum(counts.values()):>6} rows")
        if skipped:
            print("\nNot ported (Postgres-only features):")
            for item in skipped:
                print(f"  - {item}")
        if problems:
            print("\nVERIFICATION FAILED:")
            for problem in problems:
                print(f"  ! {problem}")
            return 1
        print("\nVerified: every row of every table matches the source.")
        return 0
    finally:
        await pg.execute("ROLLBACK")
        await pg.close()
        my.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
