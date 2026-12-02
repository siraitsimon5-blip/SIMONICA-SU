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

MERAH = "#B91C1C"
MERAH_MUDA = "#DC2626"
HIJAU = "#15803D"
EMAS = "#D97706"
TEKS_UTAMA = "#0F172A"
TEKS_MUTED = "#64748B"
GARIS = "#E2E8F0"


# ==========================================
# 2. DESAIN WEBSITE
# ==========================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background-color: #F4F6F9;
        color: #0F172A;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFFDFD 0%, #FEF2F2 100%);
        border-right: 1px solid #FECACA;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1360px;
    }

    .hero {
        background: linear-gradient(125deg, #7F1D1D 0%, #B91C1C 52%, #DC2626 100%);
        padding: 32px 36px;
        border-radius: 20px;
        color: #FFFFFF;
        margin-bottom: 14px;
        box-shadow: 0 12px 28px -10px rgba(185, 28, 28, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.14);
    }

    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        color: #FEF2F2;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 12px;
    }

    .hero h1 {
        color: #FFFFFF;
        font-size: 34px;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0 0 8px 0;
        line-height: 1.2;
    }

    .hero p {
        color: #FEE2E2;
        font-size: 15px;
        line-height: 1.6;
        margin: 0;
        max-width: 780px;
    }

    .status-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 10px 16px;
        margin-bottom: 20px;
        font-size: 13px;
        color: #475569;
    }

    .status-pill {
        background: #FEF2F2;
        color: #B91C1C;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 8px;
        border: 1px solid #FECACA;
    }

    .section-title {
        color: #0F172A;
        font-size: 20px;
        font-weight: 700;
        letter-spacing: -0.01em;
        margin: 10px 0 14px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .card-heading {
        color: #0F172A;
        font-size: 16px;
        font-weight: 700;
        margin: 0 0 4px 0;
    }

    .card-subtitle {
        color: #64748B;
        font-size: 12.5px;
        margin: 0 0 14px 0;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #B91C1C;
        padding: 18px 20px;
        border-radius: 16px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.07);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 13px;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #0F172A;
        font-size: 26px;
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    [data-testid="stDataFrame"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 6px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }

    div.stDownloadButton > button,
    div.stButton > button {
        background-color: #B91C1C;
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        padding: 0.55rem 1.1rem;
        font-weight: 600;
        box-shadow: 0 4px 12px rgba(185, 28, 28, 0.2);
    }

    div.stDownloadButton > button:hover,
    div.stButton > button:hover {
        background-color: #991B1B;
        color: #FFFFFF;
    }

    .footer-box {
        text-align: center;
        color: #64748B;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 18px 20px;
        margin-top: 24px;
        font-size: 13px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


def style_chart(fig, height=380, xaxis_title=None, yaxis_title=None, rotate_x=False):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color=TEKS_UTAMA, size=12),
        height=height,
        margin=dict(t=24, b=24, l=16, r=16),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text=""
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_family="Plus Jakarta Sans, sans-serif"
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=GARIS,
        title_text=xaxis_title,
        tickangle=-40 if rotate_x else 0
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        title_text=yaxis_title
    )
    return fig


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
    """
    <div style="padding: 4px 0 6px 0;">
        <div style="font-size: 22px; font-weight: 800; color: #B91C1C; letter-spacing: -0.02em;">
            🌶️ SIMONICA-SU
        </div>
        <div style="font-size: 12.5px; color: #64748B; margin-top: 2px;">
            Sistem Monitoring Cabai Sumatera Utara
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

halaman = st.sidebar.radio(
    "NAVIGASI HALAMAN",
    [
        "Dashboard Utama",
        "Produksi Cabai",
        "Harga Cabai",
        "Data Lengkap"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("#### 🎯 Filter Data")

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
    <div class="hero-badge">Provinsi Sumatera Utara</div>
    <h1>🌶️ SIMONICA-SU</h1>
    <p>
        Sistem Monitoring Cabai Sumatera Utara — Platform terintegrasi untuk
        memantau produksi, harga produsen, dan harga konsumen cabai di
        seluruh kabupaten Sumatera Utara.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="status-bar">
        <span>Halaman aktif: <strong style="color:#0F172A;">{halaman}</strong></span>
        <span class="status-pill">{len(data):,} baris data tampil</span>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 8. DASHBOARD UTAMA
# ==========================================

if halaman == "Dashboard Utama":

    st.markdown(
        '<div class="section-title">📌 Ringkasan Informasi Cabai</div>',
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

    st.markdown("<br>", unsafe_allow_html=True)

    kiri, kanan = st.columns(2)

    with kiri:
        with st.container(border=True):
            st.markdown('<div class="card-heading">Porsi Produksi per Komoditas</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-subtitle">Perbandingan kontribusi volume produksi (kw)</div>', unsafe_allow_html=True)

            produksi = (
                data.groupby("komoditas", as_index=False)
                ["produksi_kw"].sum()
            )

            fig = px.pie(
                produksi,
                names="komoditas",
                values="produksi_kw",
                hole=0.58,
                color_discrete_sequence=[MERAH, HIJAU, EMAS]
            )
            fig.update_traces(textposition="inside", textinfo="percent+label")
            fig = style_chart(fig, height=340)
            st.plotly_chart(fig, use_container_width=True)

    with kanan:
        with st.container(border=True):
            st.markdown('<div class="card-heading">Perkembangan Produksi Tahunan</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-subtitle">Akumulasi total produksi cabai per tahun</div>', unsafe_allow_html=True)

            produksi_tahun = (
                data.groupby("tahun", as_index=False)
                ["produksi_kw"].sum()
            )

            fig = px.bar(
                produksi_tahun,
                x="tahun",
                y="produksi_kw",
                text_auto=".2s",
                color_discrete_sequence=[MERAH_MUDA]
            )
            fig = style_chart(
                fig,
                height=340,
                xaxis_title="Tahun",
                yaxis_title="Produksi (kw)"
            )
            st.plotly_chart(fig, use_container_width=True)

    with st.container(border=True):
        st.markdown('<div class="card-heading">Perbandingan Rata-rata Harga Cabai</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Rata-rata harga produsen dan harga konsumen per komoditas (Rp/kg)</div>', unsafe_allow_html=True)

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
        fig = style_chart(
            fig,
            height=380,
            xaxis_title="Komoditas",
            yaxis_title="Harga (Rp/kg)"
        )
        st.plotly_chart(fig, use_container_width=True)


# ==========================================
# 9. PRODUKSI CABAI
# ==========================================

elif halaman == "Produksi Cabai":

    st.markdown(
        '<div class="section-title">📊 Statistik Produksi Cabai</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown('<div class="card-heading">Tren Produksi per Tahun</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Pergerakan volume produksi berdasarkan komoditas</div>', unsafe_allow_html=True)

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
            color_discrete_sequence=[MERAH, HIJAU, EMAS],
            labels={
                "tahun": "Tahun",
                "produksi_kw": "Produksi (kw)",
                "komoditas": "Komoditas"
            }
        )
        fig = style_chart(
            fig,
            height=400,
            xaxis_title="Tahun",
            yaxis_title="Produksi (kw)"
        )
        st.plotly_chart(fig, use_container_width=True)

    with st.container(border=True):
        st.markdown('<div class="card-heading">Produksi Berdasarkan Kabupaten</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Perbandingan produksi antar kabupaten/kota di Sumatera Utara</div>', unsafe_allow_html=True)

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
            color_discrete_sequence=[MERAH, HIJAU, EMAS],
            labels={
                "kabupaten": "Kabupaten",
                "produksi_kw": "Produksi (kw)",
                "komoditas": "Komoditas"
            }
        )
        fig = style_chart(
            fig,
            height=480,
            xaxis_title="Kabupaten",
            yaxis_title="Produksi (kw)",
            rotate_x=True
        )
        st.plotly_chart(fig, use_container_width=True)


# ==========================================
# 10. HARGA CABAI
# ==========================================

elif halaman == "Harga Cabai":

    st.markdown(
        '<div class="section-title">💰 Statistik Harga Cabai</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        jenis_harga = st.selectbox(
            "Pilih jenis harga",
            ["Harga Produsen", "Harga Konsumen"]
        )

        kolom_harga = (
            "harga_produsen_per_kg"
            if jenis_harga == "Harga Produsen"
            else "harga_konsumen_per_kg"
        )

        st.markdown(f'<div class="card-heading">Perkembangan {jenis_harga} Tahunan</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Rata-rata harga per kilogram (Rp/kg) sepanjang tahun</div>', unsafe_allow_html=True)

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
            color_discrete_sequence=[MERAH, HIJAU, EMAS],
            labels={
                "tahun": "Tahun",
                kolom_harga: "Harga (Rp/kg)",
                "komoditas": "Komoditas"
            }
        )
        fig = style_chart(
            fig,
            height=400,
            xaxis_title="Tahun",
            yaxis_title="Harga (Rp/kg)"
        )
        st.plotly_chart(fig, use_container_width=True)

    with st.container(border=True):
        st.markdown(f'<div class="card-heading">Perbandingan {jenis_harga} Antar Kabupaten</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Rata-rata harga (Rp/kg) di tiap kabupaten/kota</div>', unsafe_allow_html=True)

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
            color_discrete_sequence=[MERAH, HIJAU, EMAS],
            labels={
                "kabupaten": "Kabupaten",
                kolom_harga: "Harga (Rp/kg)",
                "komoditas":
