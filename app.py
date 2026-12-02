import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px


# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="SIMONICA-SU | Monitoring Cabai",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

MERAH = "#C62828"
HIJAU = "#2E7D32"


# ==========================================
# 2. DESAIN WEBSITE
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #F7F8FA;
    }

    [data-testid="stSidebar"] {
        background-color: #FFF5F5;
        border-right: 1px solid #F1DADA;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .hero {
        background: linear-gradient(120deg, #A71919, #D84343);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 35px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #FFEAEA;
        font-size: 16px;
        margin-bottom: 0;
    }

    .section-title {
        color: #263238;
        font-size: 21px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #E9EDEF;
        padding: 18px;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
    }

    [data-testid="stMetricValue"] {
        color: #263238;
    }

    div.stButton > button {
        border-radius: 9px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. KONEKSI DATABASE UTAMA
# ==========================================

@st.cache_data(ttl=300)
def load_data():

    database_url = st.secrets["datacabaisumut"]["url"]

    conn = psycopg2.connect(
        database_url,
        sslmode="require",
        connect_timeout=20,
        application_name="SIMONICA_SU"
    )

    try:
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

        df = pd.read_sql_query(query, conn)

    finally:
        conn.close()

    return df


# ==========================================
# 4. MEMUAT DAN MEMERIKSA DATA
# ==========================================

# DIUBAH: Inisialisasi df terlebih dahulu dan tampilkan detail error jika gagal
df = pd.DataFrame()

try:
    df = load_data()

except Exception as e:
    st.error(
        f"Koneksi database belum berhasil: {e}. "
        "Periksa pengaturan Secrets dan database Neon."
    )
    st.stop()

if df is None or df.empty:
    st.warning("Database belum memiliki data cabai.")
    st.stop()

kolom_angka = [
    "tahun",
    "produksi_kw",
    "harga_produsen_per_kg",
    "harga_konsumen_per_kg"
]

for kolom in kolom_angka:
    df[kolom] = pd.to_numeric(df[kolom], errors="coerce")

df["kabupaten"] = df["kabupaten"].astype(str)
df["komoditas"] = df["komoditas"].astype(str)


# ==========================================
# 5. SIDEBAR DAN FILTER
# ==========================================

st.sidebar.markdown(
    "<h2 style='color:#C62828;'>🌶️ SIMONICA-SU</h2>",
    unsafe_allow_html=True
)

st.sidebar.caption("Sistem Monitoring Cabai Sumatera Utara")
st.sidebar.divider()

st.sidebar.markdown("### FILTER DATA")

tahun_options = sorted(df["tahun"].dropna().unique().tolist())
kabupaten_options = sorted(df["kabupaten"].dropna().unique().tolist())
komoditas_options = sorted(df["komoditas"].dropna().unique().tolist())

pilih_tahun = st.sidebar.multiselect(
    "Tahun",
    options=tahun_options,
    default=tahun_options
)

pilih_kabupaten = st.sidebar.multiselect(
    "Kabupaten",
    options=kabupaten_options,
    default=kabupaten_options
)

pilih_komoditas = st.sidebar.multiselect(
    "Komoditas",
    options=komoditas_options,
    default=komoditas_options
)

st.sidebar.divider()

halaman = st.sidebar.radio(
    "NAVIGASI",
    [
        "Dashboard Utama",
        "Produksi Cabai",
        "Harga Cabai",
        "Data Lengkap"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Data bersumber dari database kelompok.")


# ==========================================
# 6. FILTER DATA
# ==========================================

data = df[
    df["tahun"].isin(pilih_tahun)
    & df["kabupaten"].isin(pilih_kabupaten)
    & df["komoditas"].isin(pilih_komoditas)
].copy()

if data.empty:
    st.warning("Tidak ada data untuk kombinasi filter tersebut.")
    st.stop()


# ==========================================
# 7. HEADER WEBSITE
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🌶️ SIMONICA-SU</h1>
    <p>
        Sistem Monitoring Cabai Sumatera Utara
        <br>
        Satu platform untuk memantau produksi,
        harga produsen, dan harga konsumen cabai
        di seluruh kabupaten Sumatera Utara.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Menampilkan {len(data):,} baris data berdasarkan filter yang dipilih."
)


# ==========================================
# 8. DASHBOARD UTAMA
# ==========================================

if halaman == "Dashboard Utama":

    st.markdown(
        '<div class="section-title">Ringkasan Informasi Cabai</div>',
        unsafe_allow_html=True
    )

    total_produksi = data["produksi_kw"].sum()
    rata_produsen = data["harga_produsen_per_kg"].mean()
    rata_konsumen = data["harga_konsumen_per_kg"].mean()
    jumlah_kabupaten = data["kabupaten"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Produksi", f"{total_produksi:,.0f} kw")

    c2.metric(
        "Rata-rata Harga Produsen",
        f"Rp {rata_produsen:,.0f}"
        if pd.notna(rata_produsen) else "-"
    )

    c3.metric(
        "Rata-rata Harga Konsumen",
        f"Rp {rata_konsumen:,.0f}"
        if pd.notna(rata_konsumen) else "-"
    )

    c4.metric("Kabupaten Terdata", f"{jumlah_kabupaten}")

    st.markdown("---")

    kiri, kanan = st.columns(2)

    with kiri:
        st.markdown("#### Produksi Berdasarkan Komoditas")

        produksi = (
            data.groupby("komoditas", as_index=False)
            ["produksi_kw"].sum()
        )

        fig = px.pie(
            produksi,
            names="komoditas",
            values="produksi_kw",
            hole=0.55,
            color_discrete_sequence=[MERAH, HIJAU]
        )

        fig.update_layout(
            height=350,
            margin=dict(t=20, b=20, l=10, r=10),
            legend_title_text="Komoditas"
        )

        st.plotly_chart(fig, use_container_width=True)

    with kanan:
        st.markdown("#### Perkembangan Produksi")

        produksi_tahun = (
            data.groupby("tahun", as_index=False)
            ["produksi_kw"].sum()
        )

        fig = px.bar(
            produksi_tahun,
            x="tahun",
            y="produksi_kw",
            text_auto=".2s",
            color_discrete_sequence=[MERAH]
        )

        fig.update_layout(
            height=350,
            xaxis_title="Tahun",
            yaxis_title="Produksi (kw)",
            margin=dict(t=20, b=20, l=10, r=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("#### Perbandingan Harga Cabai")

    harga = (
        data.groupby("komoditas", as_index=False)[
            ["harga_produsen_per_kg", "harga_konsumen_per_kg"]
        ].mean()
    )

    harga_long = harga.melt(
        id_vars="komoditas",
        var_name="jenis_harga",
        value_name="harga"
    )

    harga_long["jenis_harga"] = harga_long["jenis_harga"].map({
        "harga_produsen_per_kg": "Harga Produsen",
        "harga_konsumen_per_kg": "Harga Konsumen"
    })

    fig = px.bar(
        harga_long,
        x="komoditas",
        y="harga",
        color="jenis_harga",
        barmode="group",
        color_discrete_sequence=[HIJAU, MERAH],
        labels={
            "komoditas": "Komoditas",
            "harga": "Harga (Rp/kg)",
            "jenis_harga": "Jenis Harga"
        }
    )

    fig.update_layout(
        height=400,
        margin=dict(t=20, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# 9. PRODUKSI CABAI
# ==========================================

elif halaman == "Produksi Cabai":

    st.markdown("## 📊 Statistik Produksi Cabai")

    produksi_tahun = (
        data.groupby(["tahun", "komoditas"], as_index=False)
        ["produksi_kw"].sum()
    )

    fig = px.line(
        produksi_tahun,
        x="tahun",
        y="produksi_kw",
        color="komoditas",
        markers=True,
        color_discrete_sequence=[MERAH, HIJAU],
        labels={
            "tahun": "Tahun",
            "produksi_kw": "Produksi (kw)",
            "komoditas": "Komoditas"
        }
    )

    fig.update_layout(height=430)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Produksi Berdasarkan Kabupaten")

    produksi_kabupaten = (
        data.groupby(["kabupaten", "komoditas"], as_index=False)
        ["produksi_kw"].sum()
    )

    fig = px.bar(
        produksi_kabupaten,
        x="kabupaten",
        y="produksi_kw",
        color="komoditas",
        barmode="group",
        color_discrete_sequence=[MERAH, HIJAU],
        labels={
            "kabupaten": "Kabupaten",
            "produksi_kw": "Produksi (kw)",
            "komoditas": "Komoditas"
        }
    )

    fig.update_layout(
        height=500,
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# 10. HARGA CABAI
# ==========================================

elif halaman == "Harga Cabai":

    st.markdown("## 💰 Statistik Harga Cabai")

    jenis_harga = st.selectbox(
        "Pilih jenis harga",
        ["Harga Produsen", "Harga Konsumen"]
    )

    kolom_harga = (
        "harga_produsen_per_kg"
        if jenis_harga == "Harga Produsen"
        else "harga_konsumen_per_kg"
    )

    harga_tahun = (
        data.groupby(["tahun", "komoditas"], as_index=False)
        [kolom_harga].mean()
    )

    fig = px.line(
        harga_tahun,
        x="tahun",
        y=kolom_harga,
        color="komoditas",
        markers=True,
        color_discrete_sequence=[MERAH, HIJAU],
        labels={
            "tahun": "Tahun",
            kolom_harga: "Harga (Rp/kg)",
            "komoditas": "Komoditas"
        }
    )

    fig.update_layout(height=430)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Perbandingan Harga Antar Kabupaten")

    harga_kabupaten = (
        data.groupby(["kabupaten", "komoditas"], as_index=False)
        [kolom_harga].mean()
    )

    fig = px.bar(
        harga_kabupaten,
        x="kabupaten",
        y=kolom_harga,
        color="komoditas",
        barmode="group",
        color_discrete_sequence=[MERAH, HIJAU],
        labels={
            "kabupaten": "Kabupaten",
            kolom_harga: "Harga (Rp/kg)",
            "komoditas": "Komoditas"
        }
    )

    fig.update_layout(
        height=500,
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig, use_container_width=True)


# ==========================================
# 11. DATA LENGKAP
# ==========================================

elif halaman == "Data Lengkap":

    st.markdown("## 📋 Data Produksi dan Harga Cabai")

    tabel = data[
        [
            "kode_cabai",
            "tahun",
            "kabupaten",
            "komoditas",
            "produksi_kw",
            "harga_produsen_per_kg",
            "harga_konsumen_per_kg"
        ]
    ].copy()

    tabel.columns = [
        "Kode Cabai",
        "Tahun",
        "Kabupaten",
        "Komoditas",
        "Produksi (kw)",
        "Harga Produsen (Rp/kg)",
        "Harga Konsumen (Rp/kg)"
    ]

    st.dataframe(
        tabel,
        use_container_width=True,
        hide_index=True
    )

    csv = tabel.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "⬇️ Unduh Data CSV",
        data=csv,
        file_name="SIMONICA_SU_Data_Cabai.csv",
        mime="text/csv"
    )


# ==========================================
# 12. FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#64748B; padding:10px;">
        <b style="color:#C62828;">SIMONICA-SU</b>
        | Sistem Monitoring Cabai Sumatera Utara
        <br>
        Platform Informasi Produksi dan Harga Cabai
    </div>
    """,
    unsafe_allow_html=True
)
