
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


def simpan_data(data):
    if not DBS_CABAI_SUMUT:
        raise ValueError(
            "Connection string DBS_CABAI_SUMUT belum tersedia."
        )

    conn = psycopg2.connect(
        DBS_CABAI_SUMUT,
        sslmode="require",
        connect_timeout=20
    )

    try:
        with conn:
            with conn.cursor() as cur:
                if data:
                    query = """
                        INSERT INTO public.cabai_pusat (
                            kode_cabai,
                            tahun,
                            kabupaten,
                            komoditas,
                            produksi_kw,
                            harga_produsen_per_kg,
                            harga_konsumen_per_kg
                        )
                        VALUES %s
                        ON CONFLICT (kode_cabai)
                        DO UPDATE SET
                            tahun = EXCLUDED.tahun,
                            kabupaten = EXCLUDED.kabupaten,
                            komoditas = EXCLUDED.komoditas,
                            produksi_kw = EXCLUDED.produksi_kw,
                            harga_produsen_per_kg = EXCLUDED.harga_produsen_per_kg,
                            harga_konsumen_per_kg = EXCLUDED.harga_konsumen_per_kg,
                            updated_at = NOW()
                    """

                    execute_values(cur, query, data)

        print(
            f"{len(data)} data berhasil disimpan "
            "ke database utama."
        )

    finally:
        conn.close()


def main():
    print("======================================")
    print("SIMONICA-SU DATABASE SYNCHRONIZATION")
    print("======================================")

    data_cmk = ambil_data(DBS_CMK, "Cabai Merah Keriting")
    data_cr = ambil_data(DBS_CR, "Cabai Rawit")

    seluruh_data = data_cmk + data_cr

    print(f"Total data CMK: {len(data_cmk)}")
    print(f"Total data CR: {len(data_cr)}")
    print(f"Total seluruh data: {len(seluruh_data)}")

    if not seluruh_data:
        raise ValueError(
            "Kedua database sumber tidak memiliki data."
        )

    simpan_data(seluruh_data)

    print("SINKRONISASI BERHASIL!")


if __name__ == "__main__":
    main()
