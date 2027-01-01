#!/usr/bin/env python3
"""Migra la columna `payment_terms` a los nuevos valores en español.

    'xx Days'   -> 'xx Dias'   (se conserva el número: '15 Days' -> '15 Dias')
    'Immediate' -> 'Inmediato'

Se aplica a las tablas `invoices` y `vendors`, que son las que tienen
la columna `payment_terms`.

Por defecto es una SIMULACIÓN: muestra qué cambiaría, pero no guarda nada.
Los cambios solo se guardan si se pasa el argumento --commit.

Uso:
    python migrar_payment_terms.py                      # simulación
    python migrar_payment_terms.py --commit             # guarda los cambios
    python migrar_payment_terms.py --db otra.sqlite3    # otra base de datos
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


# Carpeta padre de la carpeta donde está este script
carpeta_padre = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(carpeta_padre))

DEFAULT_DATABASE_PATH = carpeta_padre / "data" / "invoices.sqlite3"

# Nombres fijos (no vienen del usuario), por eso es seguro usarlos en el SQL.
TABLES = ("invoices", "vendors")
COLUMN = "payment_terms"

# Ignora mayúsculas/minúsculas y espacios sobrantes: '30 days', ' 30  DAYS '.
DAYS_PATTERN = re.compile(r"^\s*(\d+)\s*days?\s*$", re.IGNORECASE)
IMMEDIATE_PATTERN = re.compile(r"^\s*immediate\s*$", re.IGNORECASE)


def translate_terms(value: str) -> str | None:
    """Devuelve el nuevo valor, o None si no hay nada que migrar."""
    match = DAYS_PATTERN.match(value)
    if match:
        return f"{int(match.group(1))} Dias"
    if IMMEDIATE_PATTERN.match(value):
        return "Inmediato"
    return None


def is_already_migrated(value: str) -> bool:
    return value == "Inmediato" or re.fullmatch(r"\d+ Dias", value) is not None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Migra payment_terms ('xx Days' -> 'xx Dias', "
        "'Immediate' -> 'Inmediato')."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DATABASE_PATH,
        help=f"Ruta de la base de datos SQLite (por defecto: {DEFAULT_DATABASE_PATH}).",
    )
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Guarda los cambios. Sin este argumento solo se simula y se revierte todo.",
    )
    parser.add_argument(
        "--no-backup",
        action="store_true",
        help="Con --commit, no crea una copia de seguridad antes de modificar.",
    )
    return parser.parse_args()


def table_has_column(connection: sqlite3.Connection, table: str, column: str) -> bool:
    columns = connection.execute(f"PRAGMA table_info({table})").fetchall()
    return any(row[1] == column for row in columns)


def term_counts(connection: sqlite3.Connection, table: str) -> dict[str, int]:
    rows = connection.execute(
        f"SELECT {COLUMN}, COUNT(*) FROM {table} GROUP BY {COLUMN} ORDER BY {COLUMN}"
    ).fetchall()
    return {value: count for value, count in rows}


def make_backup(connection: sqlite3.Connection, db_path: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = db_path.with_name(f"{db_path.name}.bak-{stamp}")
    target = sqlite3.connect(backup_path)
    try:
        connection.backup(target)
    finally:
        target.close()
    return backup_path


def main() -> int:
    args = parse_args()
    db_path: Path = args.db.resolve()

    if not db_path.is_file():
        print(f"Error: no existe la base de datos {db_path}", file=sys.stderr)
        return 1

    # mode=rw evita crear una base nueva por accidente si la ruta está mal.
    connection = sqlite3.connect(f"{db_path.as_uri()}?mode=rw", uri=True)
    try:
        tables = [t for t in TABLES if table_has_column(connection, t, COLUMN)]
        if not tables:
            print(
                f"Error: ninguna de las tablas {TABLES} tiene la columna '{COLUMN}'.",
                file=sys.stderr,
            )
            return 1

        print(f"Base de datos: {db_path}")
        print(
            "Modo: "
            + ("GUARDAR CAMBIOS (--commit)" if args.commit else "SIMULACIÓN (no se guarda nada)")
        )

        if args.commit and not args.no_backup:
            backup_path = make_backup(connection, db_path)
            print(f"Copia de seguridad creada: {backup_path}")

        # Una sola transacción para todas las tablas: o se aplica todo o nada.
        total_changed = 0
        unknown: list[str] = []
        for table in tables:
            print(f"\n=== Tabla '{table}' ===")
            before = term_counts(connection, table)
            print("Valores actuales:")
            if not before:
                print("  (sin registros)")
            for value, count in before.items():
                print(f"  {value!r}: {count}")

            print("Cambios:")
            table_changed = 0
            for current in before:
                new_value = translate_terms(current)
                if new_value is None:
                    if not is_already_migrated(current):
                        unknown.append(f"{table}: {current!r}")
                    continue
                if new_value == current:
                    continue
                cursor = connection.execute(
                    f"UPDATE {table} SET {COLUMN} = ? WHERE {COLUMN} = ?",
                    (new_value, current),
                )
                table_changed += cursor.rowcount
                print(f"  {current!r} -> {new_value!r}: {cursor.rowcount} registro(s)")
            if table_changed == 0:
                print("  Nada que migrar.")
            total_changed += table_changed

        if unknown:
            print("\nAviso: valores que no siguen ningún patrón conocido y NO se tocaron:")
            for item in unknown:
                print(f"  {item}")

        if args.commit:
            connection.commit()
            print(f"\nListo: {total_changed} registro(s) actualizado(s) y guardado(s).")
        else:
            connection.rollback()
            print(
                f"\nSimulación: {total_changed} registro(s) se actualizarían. "
                "No se guardó nada. Ejecutá con --commit para aplicar los cambios."
            )
        return 0
    except sqlite3.Error as error:
        connection.rollback()
        print(f"Error de base de datos, se revirtió todo: {error}", file=sys.stderr)
        return 1
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())
