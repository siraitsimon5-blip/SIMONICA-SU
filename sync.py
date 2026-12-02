import os
import psycopg2
from psycopg2.extras import execute_values

DBS_CMK = os.getenv("DBS_CMK")
DBS_CR = os.getenv("DBS_CR")
DBS_CABAI_SUMUT = os.getenv("DBS_CABAI_SUMUT")


def ambil_data(database_url, nama_komoditas):
    if not database_url:
        raise ValueError(
            f"Connection string {nama_komoditas} belum tersedia."
        )

    conn = psycopg2.connect(
        database_url,
        sslmode="require",
        connect_timeout=20
    )

    try:
        with conn.cursor() as cur:

            # PEMERIKSAAN KONEKSI DATABASE
            cur.execute("""
                SELECT
                    current_database(),
                    current_schema(),
                    to_regclass('public.cabai')
            """)

            info = cur.fetchone()

            print(f"\n--- PEMERIKSAAN {nama_komoditas} ---")
            print(f"Database aktif : {info[0]}")
            print(f"Schema aktif   : {info[1]}")
            print(f"Tabel cabai    : {info[2]}")

            if info[2] is None:
                raise RuntimeError(
                    f"Tabel public.cabai tidak ditemukan "
                    f"pada koneksi {nama_komoditas}."
                )

            # AMBIL DATA
            cur.execute("""
                SELECT
                    kode_cabai,
                    tahun,
                    kabupaten,
                    produksi_kw,
                    harga_produsen_per_kg,
                    harga_konsumen_per_kg
                FROM public.cabai
            """)

            rows = cur.fetchall()

            data = [
                (
                    row[0],
                    row[1],
                    row[2],
                    nama_komoditas,
                    row[3],
                    row[4],
                    row[5]
                )
                for row in rows
            ]

            print(f"{nama_komoditas}: {len(data)} data ditemukan.")
            return data

    finally:
        conn.close()
