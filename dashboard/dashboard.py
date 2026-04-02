import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Page config
st.set_page_config(
    page_title="Bike Sharing Dashboard",
    page_icon="🚲",
    layout="wide"
)

# Load data 
@st.cache_data
def load_data():
    df = pd.read_csv("dashboard\\main_data.csv")
    df["dteday"] = pd.to_datetime(df["dteday"])
    return df

df = load_data()

# Sidebar
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/1/17/Bicycle_icon.svg/240px-Bicycle_icon.svg.png", width=80)
st.sidebar.title("Filter Data")

# Filter Tahun
year_options = {"2011": 0, "2012": 1}
selected_years = st.sidebar.multiselect(
    "Pilih Tahun",
    options=list(year_options.keys()),
    default=list(year_options.keys())
)
yr_values = [year_options[y] for y in selected_years]

# Filter Musim
season_options = {"Spring": 1, "Summer": 2, "Fall": 3, "Winter": 4}
selected_seasons = st.sidebar.multiselect(
    "Pilih Musim",
    options=list(season_options.keys()),
    default=list(season_options.keys())
)
season_values = [season_options[s] for s in selected_seasons]

# Terapkan filter
df_filtered = df[df["yr"].isin(yr_values) & df["season"].isin(season_values)]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Total data:** {len(df_filtered):,} baris")
st.sidebar.markdown(f"**Periode:** {df_filtered['dteday'].min().strftime('%d %b %Y')} – {df_filtered['dteday'].max().strftime('%d %b %Y')}")

# Header 
st.title("🚲 Bike Sharing Dashboard")
st.markdown("Analisis pola penggunaan layanan bike sharing berdasarkan data 2011–2012.")
st.markdown("---")

#Metric cards 
col1, col2, col3, col4 = st.columns(4)
total_rentals = df_filtered["cnt"].sum()
avg_daily     = df_filtered.groupby("dteday")["cnt"].sum().mean()
total_casual  = df_filtered["casual"].sum()
total_reg     = df_filtered["registered"].sum()

col1.metric("Total Penyewaan",    f"{total_rentals:,.0f}")
col2.metric("Rata-rata per Hari", f"{avg_daily:,.0f}")
col3.metric("Casual Users",       f"{total_casual:,.0f}")
col4.metric("Registered Users",   f"{total_reg:,.0f}")

st.markdown("---")

# Helper: season label 
season_map  = {1: "Spring", 2: "Summer", 3: "Fall", 4: "Winter"}
weather_map = {1: "Clear", 2: "Mist/Cloudy", 3: "Light Snow/Rain", 4: "Heavy Rain/Snow"}
weekday_map = {0: "Sunday", 1: "Monday", 2: "Tuesday", 3: "Wednesday",
               4: "Thursday", 5: "Friday", 6: "Saturday"}

df_filtered = df_filtered.copy()
df_filtered["season_label"]  = df_filtered["season"].map(season_map)
df_filtered["weather_label"] = df_filtered["weathersit"].map(weather_map)
df_filtered["weekday_label"] = df_filtered["weekday"].map(weekday_map)


# SECTION 1 – Casual vs Registered

st.subheader("👥 Casual vs Registered Users")

tab1a, tab1b = st.tabs(["Pola per Hari dalam Seminggu", "Proporsi per Musim"])

with tab1a:
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    wkd = (df_filtered.groupby("weekday_label")[["casual", "registered"]]
                      .mean()
                      .reindex(weekday_order))

    fig, ax = plt.subplots(figsize=(10, 5))
    x     = np.arange(len(weekday_order))
    width = 0.35
    ax.bar(x - width/2, wkd["casual"],     width, label="Casual",     color="#FF6B6B")
    ax.bar(x + width/2, wkd["registered"], width, label="Registered", color="#4ECDC4")
    ax.set_xticks(x)
    ax.set_xticklabels(weekday_order, rotation=15)
    ax.set_ylabel("Rata-rata Penyewaan")
    ax.set_title("Rata-rata Penyewaan per Hari dalam Seminggu")
    ax.legend()
    sns.despine()
    st.pyplot(fig)
    plt.close()

    st.caption("💡 Registered users lebih aktif di hari kerja, sedangkan casual users memuncak di akhir pekan.")

with tab1b:
    season_order = ["Spring", "Summer", "Fall", "Winter"]
    sea = (df_filtered.groupby("season_label")[["casual", "registered"]]
                      .mean()
                      .reindex(season_order))

    fig, ax = plt.subplots(figsize=(8, 5))
    sea.plot(kind="bar", ax=ax, color=["#FF6B6B", "#4ECDC4"], edgecolor="black", linewidth=0.8)
    ax.set_xlabel("Musim")
    ax.set_ylabel("Rata-rata Penyewaan")
    ax.set_title("Rata-rata Penyewaan per Musim")
    ax.set_xticklabels(season_order, rotation=0)
    ax.legend(["Casual", "Registered"])
    sns.despine()
    st.pyplot(fig)
    plt.close()

    st.caption("💡 Fall (Gugur) adalah musim dengan penyewaan tertinggi untuk kedua tipe pengguna.")

st.markdown("---")

# SECTION 2 – Pola per Jam

st.subheader("⏰ Pola Penyewaan per Jam")

hourly = df_filtered.groupby("hr")[["casual", "registered", "cnt"]].mean()

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(hourly.index, hourly["casual"],     marker="o", label="Casual",     color="#FF6B6B", linewidth=2)
ax.plot(hourly.index, hourly["registered"], marker="s", label="Registered", color="#4ECDC4", linewidth=2)
ax.plot(hourly.index, hourly["cnt"],        marker="^", label="Total",      color="#2E86AB", linewidth=2.5, linestyle="--")

# Highlight peak hours
for peak in [8, 17, 18]:
    ax.axvline(x=peak, color="gray", linestyle=":", alpha=0.6)

ax.set_xticks(range(0, 24))
ax.set_xlabel("Jam (0–23)")
ax.set_ylabel("Rata-rata Penyewaan")
ax.set_title("Pola Penyewaan per Jam dalam Sehari")
ax.legend()
sns.despine()
st.pyplot(fig)
plt.close()

st.caption("💡 Terdapat dua puncak penyewaan: pagi (07–09) dan sore (17–19), mencerminkan jam sibuk commuting.")

st.markdown("---")

# SECTION 3 – Pengaruh Cuaca & Musim

st.subheader("🌤️ Pengaruh Cuaca & Musim")

col_a, col_b = st.columns(2)

with col_a:
    weather_order = ["Clear", "Mist/Cloudy", "Light Snow/Rain"]
    wth = (df_filtered.groupby("weather_label")["cnt"]
                      .mean()
                      .reindex(weather_order)
                      .dropna())

    colors_w = ["#FFD93D", "#95E1D3", "#4D96FF"][:len(wth)]
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(wth.index, wth.values, color=colors_w, edgecolor="black", linewidth=0.8)
    for bar, val in zip(bars, wth.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
                f"{val:.0f}", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("Rata-rata Penyewaan per Jam")
    ax.set_title("Rata-rata Penyewaan per Kondisi Cuaca")
    sns.despine()
    st.pyplot(fig)
    plt.close()

with col_b:
    weather_features = ["temp", "hum", "windspeed"]
    correlations = df_filtered[weather_features + ["cnt"]].corr()["cnt"].drop("cnt")

    fig, ax = plt.subplots(figsize=(6, 4))
    colors_c = ["#FF6B6B" if x < 0 else "#4ECDC4" for x in correlations]
    bars = ax.barh(correlations.index, correlations.values, color=colors_c, edgecolor="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    for bar, val in zip(bars, correlations.values):
        ax.text(val + (0.01 if val >= 0 else -0.01), bar.get_y() + bar.get_height()/2,
                f"{val:.2f}", va="center", ha="left" if val >= 0 else "right", fontsize=9)
    ax.set_xlabel("Korelasi Pearson")
    ax.set_title("Korelasi Faktor Cuaca dengan Penyewaan")
    sns.despine()
    st.pyplot(fig)
    plt.close()

st.caption("💡 Temperatur adalah faktor cuaca paling berpengaruh (korelasi positif), sementara kelembapan dan angin berpengaruh negatif.")

st.markdown("---")

# SECTION 4 – Heatmap Hari vs Jam

st.subheader("🗓️ Heatmap Penyewaan: Hari vs Jam")

pivot = df_filtered.pivot_table(values="cnt", index="weekday", columns="hr", aggfunc="mean")
pivot.index = [weekday_map[i] for i in pivot.index]

fig, ax = plt.subplots(figsize=(16, 5))
sns.heatmap(pivot, cmap="YlOrRd", linewidths=0.4, ax=ax,
            cbar_kws={"label": "Rata-rata Penyewaan"})
ax.set_xlabel("Jam")
ax.set_ylabel("Hari")
ax.set_title("Rata-rata Penyewaan per Jam dan Hari dalam Seminggu")
st.pyplot(fig)
plt.close()

st.caption("💡 Warna merah gelap menunjukkan jam dan hari dengan permintaan tertinggi — weekday rush hours paling menonjol.")

st.markdown("---")

# Footer 
st.markdown(
    "<div style='text-align:center; color:gray; font-size:0.85em;'>"
    "Bike Sharing Dashboard · Proyek Analisis Data · Dicoding"
    "</div>",
    unsafe_allow_html=True
)
