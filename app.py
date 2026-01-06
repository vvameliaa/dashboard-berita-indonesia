import streamlit as st
import pandas as pd
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import nltk
nltk.download('stopwords')


# =====================
# CONFIG
# =====================
st.set_page_config(
    page_title="Dashboard Tren & Topik Berita Indonesia",
    layout="wide"
)

st.title("📊 Dashboard Analisis Tren & Topik Berita Indonesia")
st.caption("Pemrosesan dan Visualisasi Data")

# =====================
# LOAD DATA
# =====================
@st.cache_data
def load_data():
    df = pd.read_csv("dataset_berita_bersih.csv")
    df['published date'] = pd.to_datetime(df['published date'])
    return df

df = load_data()

# =====================
# SIDEBAR FILTER
# =====================
st.sidebar.header("🔎 Filter Data")

min_date = df['published date'].min().date()
max_date = df['published date'].max().date()

date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    [min_date, max_date]
)

portal_selected = st.sidebar.multiselect(
    "Portal Berita",
    options=df['portal_berita'].unique(),
    default=df['portal_berita'].unique()
)

recent_days = st.sidebar.slider(
    "Topik Terbaru (hari terakhir)",
    min_value=7,
    max_value=90,
    value=30
)

# =====================
# FILTER DATA
# =====================
filtered_df = df[
    (df['published date'].dt.date >= date_range[0]) &
    (df['published date'].dt.date <= date_range[1]) &
    (df['portal_berita'].isin(portal_selected))
]

recent_df = filtered_df[
    filtered_df['published date'] >=
    filtered_df['published date'].max() - pd.Timedelta(days=recent_days)
]

# =====================
# TREN JUMLAH BERITA
# =====================
st.subheader("📈 Tren Jumlah Berita per Hari")

trend = (
    filtered_df
    .groupby(filtered_df['published date'].dt.date)
    .size()
)

st.line_chart(trend)

st.caption(
    "Grafik ini menunjukkan tren jumlah berita online yang berhasil dikumpulkan "
    "melalui proses web crawling pada setiap tanggal publikasi dalam periode penelitian. "
    "Pola kenaikan dan penurunan jumlah berita mencerminkan intensitas pemberitaan media "
    "terhadap isu-isu tertentu pada waktu tertentu."
)


# =====================
# KEYWORD ANALYSIS
# =====================
def get_top_keywords(series, n=20):
    return Counter(" ".join(series).split()).most_common(n)

col1, col2 = st.columns(2)

with col1:
    
    st.subheader("🔑 Kata Kunci Dominan (Periode Crawling)")

    global_keywords = get_top_keywords(filtered_df['clean_text'])
    st.dataframe(
        pd.DataFrame(global_keywords, columns=["Kata", "Frekuensi"])
    )

    st.caption(
    "Daftar kata kunci dominan ini diperoleh dari hasil text pre-processing "
    "terhadap seluruh berita yang dikumpulkan selama periode crawling. "
    "Kata kunci dengan frekuensi tertinggi merepresentasikan topik-topik "
    "yang paling sering dibahas oleh media online Indonesia dalam periode tersebut."
)

with col2:
    st.subheader(f"🔥 Kata Kunci Dominan ({recent_days} Hari Terakhir)")
    recent_keywords = get_top_keywords(recent_df['clean_text'])
    st.dataframe(
        pd.DataFrame(recent_keywords, columns=["Kata", "Frekuensi"])
    )

    st.caption(
    f"Visualisasi ini menampilkan kata kunci yang paling sering muncul "
    f"dalam {recent_days} hari terakhir berdasarkan tanggal publikasi berita. "
    "Hasil ini digunakan untuk mengidentifikasi topik terkini atau isu aktual "
    "yang sedang menjadi fokus pemberitaan media online."
)


# =====================
# WORDCLOUD
# =====================
st.subheader("☁️ WordCloud Topik Berita")

wc = WordCloud(
    width=1000,
    height=400,
    background_color="white"
).generate(" ".join(filtered_df['clean_text']))

fig, ax = plt.subplots(figsize=(12, 4))
ax.imshow(wc)
ax.axis("off")
st.pyplot(fig)
st.caption(
    "WordCloud ini merepresentasikan distribusi kata kunci hasil text pre-processing "
    "dari seluruh berita pada periode yang dipilih. Ukuran kata menunjukkan tingkat "
    "frekuensi kemunculan kata tersebut, sehingga kata yang lebih besar menandakan "
    "topik yang lebih dominan dalam pemberitaan."
)


# =====================
# PORTAL BERITA PALING AKTIF (TOP 10 + OTHERS)
# =====================

def autopct_format(pct):
    return f"{pct:.1f}%"

st.subheader("📰 Portal Berita Paling Aktif")

portal_count = filtered_df['portal_berita'].value_counts()

top_n = 10
top_portal = portal_count.head(top_n)
others = portal_count[top_n:].sum()

portal_pie = top_portal.copy()
portal_pie["Others"] = others

colors = [
    "#4C72B0", "#55A868", "#C44E52", "#8172B3", "#CCB974",
    "#64B5CD", "#DD8452", "#8C8C8C", "#937860", "#DA8BC3",
    "#BDBDBD"  # Others
]

fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    portal_pie,
    colors=colors,
    autopct=autopct_format,
    startangle=90,
    pctdistance=0.72,              # jarak angka dari pusat
    textprops={'fontsize': 8}      # kecilkan font
)

ax.legend(
    wedges,
    portal_pie.index,
    title="Portal Berita",
    loc="center left",
    bbox_to_anchor=(1, 0.5),
    fontsize=9
)

ax.axis("equal")
st.pyplot(fig)

total_portal = filtered_df['portal_berita'].nunique()

st.caption(
    f"Visualisasi ini menunjukkan proporsi kontribusi Top 10 portal berita paling aktif "
    f"dalam menghasilkan konten berita dari total {total_portal} portal berita "
    "yang berhasil dikumpulkan. Portal dengan jumlah berita relatif kecil "
    "digabungkan ke dalam kategori Others untuk mempermudah interpretasi data."
)





# =====================
# INSIGHT
# =====================

peak_date = trend.idxmax()
peak_value = trend.max()

peak_day_df = filtered_df[
    filtered_df['published date'].dt.date == peak_date
]

top_portal_peak = peak_day_df['portal_berita'].value_counts().idxmax()


st.subheader("🧠 Insight Otomatis")

st.markdown(f"""
- Berdasarkan hasil analisis tren, jumlah berita mencapai **puncak tertinggi pada tanggal {peak_date}**
  dengan total **{peak_value} artikel**, yang mengindikasikan adanya **peristiwa atau isu nasional
  yang mendapat perhatian intens dari media online** pada periode tersebut.
  
- Analisis kata kunci selama **periode crawling** menunjukkan bahwa topik yang paling dominan
  berkaitan dengan **“{global_keywords[0][0]}”**, yang merepresentasikan fokus utama pemberitaan
  media online Indonesia dalam rentang waktu penelitian.
  
- Sementara itu, dalam **{recent_days} hari terakhir**, kata kunci dominan bergeser ke
  **“{recent_keywords[0][0]}”**, yang menunjukkan adanya **dinamika dan perubahan isu**
  seiring perkembangan peristiwa terkini.
  
- Perbedaan topik dominan antara keseluruhan periode dan periode terbaru menunjukkan bahwa
  **media online bersifat responsif terhadap isu aktual**, serta menyesuaikan intensitas
  pemberitaan berdasarkan relevansi dan kepentingan publik.
""")

