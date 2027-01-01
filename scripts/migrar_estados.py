#!/usr/bin/env python3
"""Migra la columna `status` de la tabla `invoices` a los nuevos valores.

    Draft  -> BORRADOR
    Posted -> PUBLICADO
    PAID   -> PAGADO

Por defecto es una SIMULACIÓN: muestra qué cambiaría, pero no guarda nada.
Los cambios solo se guardan si se pasa el argumento --commit.

Uso:
    python migrar_estados.py                      # simulación
    python migrar_estados.py --commit             # guarda los cambios
    python migrar_estados.py --db otra.sqlite3    # otra base de datos
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


# Carpeta padre de la carpeta donde está este script
carpeta_padre = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(carpeta_padre))

DEFAULT_DATABASE_PATH = carpeta_padre / "data" / "invoices.sqlite3"

# La comparación ignora mayúsculas/minúsculas y espacios alrededor,
# así "Draft", "DRAFT" y "draft " se migran igual.
STATUS_MAP = {
    "draft": "BORRADOR",
    "posted": "PUBLICADO",
    "paid": "PAGADO",
}
VALID_STATUSES = set(STATUS_MAP.values())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Migra los estados de las facturas (Draft/Posted/PAID) a "
        "BORRADOR/PUBLICADO/PAGADO."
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


def status_counts(connection: sqlite3.Connection) -> dict[str, int]:
    rows = connection.execute(
        "SELECT status, COUNT(*) FROM invoices GROUP BY status ORDER BY status"
    ).fetchall()
    return {status: count for status, count in rows}


def print_counts(title: str, counts: dict[str, int]) -> None:
    print(title)
    if not counts:
        print("  (sin facturas)")
    for status, count in counts.items():
        print(f"  {status!r}: {count}")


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
        has_table = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'invoices'"
        ).fetchone()
        if not has_table:
            print("Error: la base de datos no tiene la tabla 'invoices'.", file=sys.stderr)
            return 1

        print(f"Base de datos: {db_path}")
        print(f"Modo: {'GUARDAR CAMBIOS (--commit)' if args.commit else 'SIMULACIÓN (no se guarda nada)'}\n")

        before = status_counts(connection)
        print_counts("Estados actuales:", before)

        if args.commit and not args.no_backup:
            backup_path = make_backup(connection, db_path)
            print(f"\nCopia de seguridad creada: {backup_path}")

        # Una sola transacción: o se aplica todo o no se aplica nada.
        total_changed = 0
        print("\nCambios:")
        for current in before:
            target = STATUS_MAP.get(current.strip().lower())
            if target is None or current == target:
                continue
            cursor = connection.execute(
                "UPDATE invoices SET status = ? WHERE status = ?", (target, current)
            )
            total_changed += cursor.rowcount
            print(f"  {current!r} -> {target!r}: {cursor.rowcount} factura(s)")

        if total_changed == 0:
            print("  Nada que migrar: no hay estados antiguos.")

        after = status_counts(connection)
        print()
        print_counts("Estados después de la migración:", after)

        unknown = [status for status in after if status not in VALID_STATUSES]
        if unknown:
            print(
                "\nAviso: hay estados que no están en el mapa y NO se tocaron: "
                + ", ".join(repr(status) for status in unknown)
            )

        if args.commit:
            connection.commit()
            print(f"\nListo: {total_changed} factura(s) actualizada(s) y guardada(s).")
        else:
            connection.rollback()
            print(
                f"\nSimulación: {total_changed} factura(s) se actualizarían. "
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
