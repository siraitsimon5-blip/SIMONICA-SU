import os
import sys
import pandas as pd
import psycopg2


def get_database_url():
    env_url = (
        os.getenv("DATACABAISUMUT_URL")
        or os.getenv("DATAWAREHOUSE_URL")
        or os.getenv("DATABASE_URL")
    )
    if env_url:
        return env_url

    try:
        import streamlit as st
        return st.secrets["datacabaisumut"]["url"]
    except Exception as e:
        print(f"ERROR: URL database tidak ditemukan: {e}")
        sys.exit(1)


def load_data():
    database_url = get_database_url()
    conn = None

    try:
        conn = psycopg2.connect(
            database_url,
            sslmode="require",
            connect_timeout=20,
            application_name="SIMONICA_SU_SYNC"
        )

        query = """
            SELECT
                kode_cabai,
                tahun,
                kabupaten,
                komoditas,
                produksi_kw,
                harga_produsen_per_kg,
                harga_konsumen_per_kg
            FROM public.cabai_pusat
            ORDER BY tahun, kabupaten, komoditas
        """

        return pd.read_sql_query(query, conn)

    except psycopg2.Error as e:
        print(f"Database Error: {type(e).__name__}: {e}")
        sys.exit(1)

    except Exception as e:
        print(f"Application Error: {type(e).__name__}: {e}")
        sys.exit(1)

    finally:
        if conn is not None:
            conn.close()


def main():
    df = pd.DataFrame()

    try:
        df = load_data()
    except Exception as e:
        print(f"ERROR saat memuat data: {e}")
        sys.exit(1)

    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        print("ERROR: DataFrame kosong atau tidak ada data pada tabel public.cabai_pusat.")
        sys.exit(1)

    kolom_angka = [
        "tahun",
        "produksi_kw",
        "harga_produsen_per_kg",
        "harga_konsumen_per_kg"
    ]

    for kolom in kolom_angka:
        if kolom in df.columns:
            df[kolom] = pd.to_numeric(df[kolom], errors="coerce")

    if "kabupaten" in df.columns:
        df["kabupaten"] = df["kabupaten"].astype(str)

    if "komoditas" in df.columns:
        df["komoditas"] = df["komoditas"].astype(str)

    output_dir = "data"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "cabai_pusat_sync.csv")
    df.to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"Sinkronisasi berhasil. {len(df)} baris tersimpan ke {output_file}.")


if __name__ == "__main__":
    main()
