import os
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 1. KONFIGURASI HALAMAN (WAJIB DI ATAS)
# ==========================================
st.set_page_config(
    page_title="SIMONICA-SU | Monitoring Cabai Sumatera Utara",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# 2. FUNGSI BANTUAN & LOAD DATA
# ==========================================
KABUPATEN_SUMUT = [
    "Kab. Asahan",
    "Kab. Batu Bara",
    "Kab. Dairi",
    "Kab. Deli Serdang",
    "Kab. Humbang Hasundutan",
    "Kab. Karo",
    "Kab. Labuhanbatu",
    "Kab. Labuhanbatu Selatan",
    "Kab. Labuhanbatu Utara",
    "Kab. Langkat",
    "Kab. Mandailing Natal",
    "Kab. Nias",
    "Kab. Nias Barat",
    "Kab. Nias Selatan",
    "Kab. Nias Utara",
    "Kab. Padang Lawas",
    "Kab. Padang Lawas Utara",
    "Kab. Pakpak Bharat",
    "Kab. Samosir",
    "Kab. Serdang Bedagai",
    "Kab. Simalungun",
    "Kab. Tapanuli Selatan",
    "Kab. Tapanuli Tengah",
    "Kab. Tapanuli Utara",
    "Kab. Toba",
    "Kota Binjai",
    "Kota Gunungsitoli",
    "Kota Medan",
    "Kota Padangsidimpuan",
    "Kota Pematangsiantar",
    "Kota Sibolga",
    "Kota Tanjungbalai",
    "Kota Tebing Tinggi",
]

KOMODITAS_LIST = ["Cabai Merah", "Cabai Rawit"]


def generate_sample_data() -> pd.DataFrame:
    """Data contoh bila file dataset lokal belum tersedia."""
    rng = np.random.default_rng(42)
    rows = []
    years = ["2021", "2022", "2023", "2024"]
    kab_subset = KABUPATEN_SUMUT[:22]

    for yr in years:
        for kab in kab_subset:
            for kom in KOMODITAS_LIST:
                base_prod = rng.uniform(5000, 95000) if kom == "Cabai Merah" else rng.uniform(2500, 55000)
                produsen = rng.uniform(19000, 32000)
                konsumen = produsen + rng.uniform(10000, 24000)
                rows.append(
                    {
                        "Tahun": yr,
                        "Kabupaten": kab,
                        "Komoditas": kom,
                        "Produksi_kw": round(float(base_prod), 2),
                        "Luas_Panen_ha": round(float(base_prod / rng.uniform(80, 140)), 2),
                        "Harga_Produsen": round(float(produsen), 0),
                        "Harga_Konsumen": round(float(konsumen), 0),
                    }
                )
    return pd.DataFrame(rows)


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Menyesuaikan variasi nama kolom umum agar konsisten."""
    rename_map = {}
    for col in df.columns:
        c_low = col.strip().lower()
        if c_low in ["tahun", "year"]:
            rename_map[col] = "Tahun"
        elif c_low in ["kabupaten", "kabupaten/kota", "kab_kota", "wilayah", "daerah"]:
            rename_map[col] = "Kabupaten"
        elif c_low in ["komoditas", "jenis_cabai", "jenis cabai", "kategori"]:
            rename_map[col] = "Komoditas"
        elif "produksi" in c_low:
            rename_map[col] = "Produksi_kw"
        elif "luas" in c_low or "panen" in c_low:
            rename_map[col] = "Luas_Panen_ha"
        elif "produsen" in c_low or "petani" in c_low:
            rename_map[col] = "Harga_Produsen"
        elif "konsumen" in c_low or "eceran" in c_low or "pasar" in c_low:
            rename_map[col] = "Harga_Konsumen"

    df = df.rename(columns=rename_map).copy()

    # Pastikan kolom wajib tersedia
    if "Tahun" not in df.columns:
        df["Tahun"] = "2024"
    if "Kabupaten" not in df.columns:
        df["Kabupaten"] = "Kab. Karo"
    if "Komoditas" not in df.columns:
        df["Komoditas"] = "Cabai Merah"
    if "Produksi_kw" not in df.columns:
        df["Produksi_kw"] = 10000.0
    if "Luas_Panen_ha" not in df.columns:
        df["Luas_Panen_ha"] = df["Produksi_kw"] / 100.0
    if "Harga_Produsen" not in df.columns:
        df["Harga_Produsen"] = 25000.0
    if "Harga_Konsumen" not in df.columns:
        df["Harga_Konsumen"] = df["Harga_Produsen"] + 15000.0

    # Bersihkan tipe data numerik & tahun (tanpa .0)
    for num_col in ["Produksi_kw", "Luas_Panen_ha", "Harga_Produsen", "Harga_Konsumen"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0.0)

    tahun_num = pd.to_numeric(df["Tahun"], errors="coerce")
    df["Tahun"] = np.where(
        tahun_num.notna(),
        tahun_num.fillna(0).astype(int).astype(str),
        df["Tahun"].astype(str).str.strip(),
    )
    df["Kabupaten"] = df["Kabupaten"].astype(str).str.strip()
    df["Komoditas"] = df["Komoditas"].astype(str).str.strip()
    df["Margin_Harga"] = df["Harga_Konsumen"] - df["Harga_Produsen"]

    return df


@st.cache_data
def load_data() -> tuple[pd.DataFrame, str]:
    """Memuat dataset dari file lokal jika ada, atau memakai data contoh."""
    candidate_files = [
        "data_cabai.csv",
        "data_cabai_sumut.csv",
        "cabai_sumut.csv",
        "data_cabai.xlsx",
        "cabai_sumut.xlsx",
    ]
    for fname in candidate_files:
        if os.path.exists(fname):
            if fname.endswith(".xlsx"):
                raw_df = pd.read_excel(fname)
            else:
                raw_df = pd.read_csv(fname)
            return normalize_columns(raw_df), f"File lokal: {fname}"

    return normalize_columns(generate_sample_data()), "Data simulasi bawaan (letakkan file CSV/Excel di folder repo untuk data asli)"


def format_ringkas_kw(val: float) -> str:
    """Format angka kwintal agar tidak kepanjangan di kartu metrik."""
    if abs(val) >= 1_000_000:
        return f"{val / 1_000_000:,.2f} Juta kw"
    if abs(val) >= 1_000:
        return f"{val / 1_000:,.1f} Ribu kw"
    return f"{val:,.0f} kw"


df, sumber_status = load_data()

# ==========================================
# 3. SIDEBAR: FILTER & NAVIGASI
# ==========================================
st.sidebar.markdown("## 🌶️ SIMONICA-SU")
st.sidebar.caption("Sistem Monitoring Cabai Sumatera Utara")
st.sidebar.divider()
st.sidebar.markdown("### FILTER DATA")

# Filter Tahun (sudah bersih tanpa .0)
tahun_options = sorted(df["Tahun"].unique())
selected_tahun = st.sidebar.multiselect(
    "Tahun",
    options=tahun_options,
    default=tahun_options,
)

# Filter Kabupaten dengan opsi Pilih Semua
kab_options = sorted(df["Kabupaten"].unique())
pilih_semua_kab = st.sidebar.checkbox("Pilih Semua Kabupaten/Kota", value=True)
if pilih_semua_kab:
    selected_kab = kab_options
else:
    default_kab = kab_options[:5] if len(kab_options) >= 5 else kab_options
    selected_kab = st.sidebar.multiselect(
        "Pilih Kabupaten/Kota",
        options=kab_options,
        default=default_kab,
    )

# Filter Komoditas
kom_options = sorted(df["Komoditas"].unique())
selected_komoditas = st.sidebar.multiselect(
    "Komoditas",
    options=kom_options,
    default=kom_options,
)

st.sidebar.divider()
menu = st.sidebar.radio(
    "NAVIGASI",
    ["Dashboard Utama", "Produksi Cabai", "Harga Cabai", "Data Lengkap"],
)

st.sidebar.divider()
st.sidebar.caption("Sumber: BPS & Dinas Pertanian Prov. Sumatera Utara")
st.sidebar.caption(sumber_status)

# Terapkan filter
df_filtered = df[
    df["Tahun"].isin(selected_tahun)
    & df["Kabupaten"].isin(selected_kab)
    & df["Komoditas"].isin(selected_komoditas)
].copy()

# ==========================================
# 4. HEADER & PENGECEKAN DATA KOSONG
# ==========================================
st.markdown(
    """
    <div style="background: linear-gradient(135deg, #991b1b 0%, #dc2626 100%);
                padding: 22px 26px;
                border-radius: 14px;
                color: #ffffff;
                margin-bottom: 16px;">
        <h1 style="margin: 0; font-size: 2rem; color: #ffffff;">🌶️ SIMONICA-SU</h1>
        <p style="margin: 4px 0 0 0; font-size: 1.05rem; font-weight: 600; color: #fef2f2;">
            Sistem Monitoring Cabai Sumatera Utara
        </p>
        <p style="margin: 8px 0 0 0; font-size: 0.92rem; color: #fee2e2;">
            Platform pemantauan produksi, luas panen, harga produsen, harga konsumen, dan margin pemasaran cabai di Sumatera Utara.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df_filtered.empty:
    st.warning("Tidak ada data yang cocok dengan kombinasi filter saat ini. Silakan centang minimal satu pilihan pada Tahun, Kabupaten/Kota, dan Komoditas.")
    st.stop()

# Hitung metrik utama
total_prod_kw = float(df_filtered["Produksi_kw"].sum())
total_luas_ha = float(df_filtered["Luas_Panen_ha"].sum())
avg_produsen = float(df_filtered["Harga_Produsen"].mean())
avg_konsumen = float(df_filtered["Harga_Konsumen"].mean())
avg_margin = float(df_filtered["Margin_Harga"].mean())
jml_kab = int(df_filtered["Kabupaten"].nunique())

st.caption(
    f"Menampilkan **{len(df_filtered):,}** baris data | "
    f"Tahun: **{', '.join(selected_tahun)}** | "
    f"Komoditas: **{', '.join(selected_komoditas)}**"
)

# ==========================================
# 5. HALAMAN BERDASARKAN MENU NAVIGASI
# ==========================================
if menu == "Dashboard Utama":
    st.subheader("Ringkasan Informasi Cabai")

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.metric(
            label="Total Produksi",
            value=format_ringkas_kw(total_prod_kw),
            delta=f"{total_luas_ha:,.0f} ha",
            delta_color="off",
        )
    with k2:
        st.metric(
            label="Rata-rata Harga Produsen",
            value=f"Rp {avg_produsen:,.0f}/kg",
        )
    with k3:
        st.metric(
            label="Rata-rata Harga Konsumen",
            value=f"Rp {avg_konsumen:,.0f}/kg",
        )
    with k4:
        st.metric(
            label="Rata-rata Selisih Harga",
            value=f"Rp {avg_margin:,.0f}/kg",
            delta="Konsumen - Produsen",
            delta_color="off",
        )
    with k5:
        st.metric(
            label="Wilayah Terdata",
            value=f"{jml_kab} Kab/Kota",
        )

    st.divider()

    g_kiri, g_kanan = st.columns(2)

    with g_kiri:
        st.markdown("### Porsi Produksi per Komoditas")
        prod_kom = (
            df_filtered.groupby("Komoditas", as_index=False)["Produksi_kw"]
            .sum()
            .sort_values("Produksi_kw", ascending=False)
        )
        fig_kom = px.pie(
            prod_kom,
            names="Komoditas",
            values="Produksi_kw",
            hole=0.45,
            labels={"Produksi_kw": "Produksi (kw)"},
        )
        fig_kom.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig_kom, use_container_width=True)

    with g_kanan:
        st.markdown("### Tren Produksi Tahunan")
        prod_thn = (
            df_filtered.groupby(["Tahun", "Komoditas"], as_index=False)["Produksi_kw"]
            .sum()
            .sort_values("Tahun")
        )
        fig_thn = px.bar(
            prod_thn,
            x="Tahun",
            y="Produksi_kw",
            color="Komoditas",
            barmode="group",
            text_auto=".3s",
            labels={
                "Tahun": "Tahun",
                "Produksi_kw": "Produksi (kw)",
            },
        )
        st.plotly_chart(fig_thn, use_container_width=True)

    st.markdown("### Perbandingan Rata-rata Harga Produsen vs Konsumen")
    harga_kom = (
        df_filtered.groupby("Komoditas", as_index=False)[
            ["Harga_Produsen", "Harga_Konsumen", "Margin_Harga"]
        ]
        .mean()
    )
    harga_melt = harga_kom.melt(
        id_vars="Komoditas",
        value_vars=["Harga_Produsen", "Harga_Konsumen"],
        var_name="Tingkat Harga",
        value_name="Harga_Rp_Kg",
    )
    label_tingkat = {
        "Harga_Produsen": "Harga Produsen",
        "Harga_Konsumen": "Harga Konsumen",
    }
    harga_melt["Tingkat Harga"] = harga_melt["Tingkat Harga"].replace(label_tingkat)

    fig_harga = px.bar(
        harga_melt,
        x="Komoditas",
        y="Harga_Rp_Kg",
        color="Tingkat Harga",
        barmode="group",
        text_auto=",.0f",
        labels={
            "Komoditas": "Komoditas",
            "Harga_Rp_Kg": "Harga (Rp/kg)",
            "Tingkat Harga": "Tingkat Harga",
        },
    )
    st.plotly_chart(fig_harga, use_container_width=True)

elif menu == "Produksi Cabai":
    st.subheader("Analisis Produksi & Luas Panen Cabai")

    p1, p2, p3 = st.columns(3)
    with p1:
        st.metric("Total Produksi", format_ringkas_kw(total_prod_kw))
    with p2:
        st.metric("Total Luas Panen", f"{total_luas_ha:,.0f} ha")
    with p3:
        produktivitas = (total_prod_kw / total_luas_ha) if total_luas_ha > 0 else 0.0
        st.metric("Rata-rata Produktivitas", f"{produktivitas:,.2f} kw/ha")

    st.divider()

    top_kab = (
        df_filtered.groupby("Kabupaten", as_index=False)["Produksi_kw"]
        .sum()
        .sort_values("Produksi_kw", ascending=False)
        .head(15)
    )
    fig_top_kab = px.bar(
        top_kab.sort_values("Produksi_kw", ascending=True),
        x="Produksi_kw",
        y="Kabupaten",
        orientation="h",
        text_auto=".3s",
        title="Top 15 Kabupaten/Kota dengan Produksi Tertinggi",
        labels={
            "Produksi_kw": "Total Produksi (kw)",
            "Kabupaten": "Kabupaten/Kota",
        },
    )
    st.plotly_chart(fig_top_kab, use_container_width=True)

    st.markdown("### Ringkasan Produksi per Kabupaten/Kota")
    tabel_prod = (
        df_filtered.groupby(["Kabupaten", "Komoditas"], as_index=False)[
            ["Produksi_kw", "Luas_Panen_ha"]
        ]
        .sum()
        .sort_values("Produksi_kw", ascending=False)
    )
    st.dataframe(tabel_prod, use_container_width=True, hide_index=True)

elif menu == "Harga Cabai":
    st.subheader("Analisis Harga Produsen, Harga Konsumen & Selisih")

    h1, h2, h3 = st.columns(3)
    with h1:
        st.metric("Rata-rata Harga Produsen", f"Rp {avg_produsen:,.0f}/kg")
    with h2:
        st.metric("Rata-rata Harga Konsumen", f"Rp {avg_konsumen:,.0f}/kg")
    with h3:
        st.metric("Rata-rata Selisih Harga", f"Rp {avg_margin:,.0f}/kg")

    st.divider()

    tren_harga = (
        df_filtered.groupby(["Tahun", "Komoditas"], as_index=False)[
            ["Harga_Produsen", "Harga_Konsumen"]
        ]
        .mean()
        .sort_values("Tahun")
    )
    tren_melt = tren_harga.melt(
        id_vars=["Tahun", "Komoditas"],
        value_vars=["Harga_Produsen", "Harga_Konsumen"],
        var_name="Jenis_Harga",
        value_name="Harga_Rp_Kg",
    )
    tren_melt["Seri"] = (
        tren_melt["Komoditas"]
        + " - "
        + tren_melt["Jenis_Harga"].replace(
            {
                "Harga_Produsen": "Produsen",
                "Harga_Konsumen": "Konsumen",
            }
        )
    )

    fig_tren_harga = px.line(
        tren_melt,
        x="Tahun",
        y="Harga_Rp_Kg",
        color="Seri",
        markers=True,
        title="Perkembangan Rata-rata Harga per Tahun (Rp/kg)",
        labels={
            "Tahun": "Tahun",
            "Harga_Rp_Kg": "Harga (Rp/kg)",
            "Seri": "Komoditas & Tingkat Harga",
        },
    )
    st.plotly_chart(fig_tren_harga, use_container_width=True)

    st.markdown("### Rata-rata Harga per Kabupaten/Kota")
    tabel_harga = (
        df_filtered.groupby(["Kabupaten", "Komoditas"], as_index=False)[
            ["Harga_Produsen", "Harga_Konsumen", "Margin_Harga"]
        ]
        .mean()
        .round(0)
        .sort_values("Margin_Harga", ascending=False)
    )
    st.dataframe(tabel_harga, use_container_width=True, hide_index=True)

elif menu == "Data Lengkap":
    st.subheader("Data Lengkap Terfilter")

    csv_bytes = df_filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Unduh Data Terfilter (CSV)",
        data=csv_bytes,
        file_name="simonica_su_data_terfilter.csv",
        mime="text/csv",
    )

    st.dataframe(df_filtered, use_container_width=True, hide_index=True)
