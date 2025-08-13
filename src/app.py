import pandas as pd
import streamlit as st
import plotly.express as px
import io
import os
from functions.data_functions import init_session
# =========================
# 0. Session state init for caching
# =========================
init_session()
# =========================
# 1. Data Load and Preparation
# =========================

base_dir = os.path.dirname(__file__)  # Directory of this script
file_path = os.path.join(base_dir, '..', 'data', 'amazon.csv')

st.session_state['data'] = pd.read_csv(file_path).dropna(subset=["actual_price", "rating", "rating_count"])

df = st.session_state['data']
price_columns = ['actual_price', 'discounted_price']
for price_column in price_columns:
    df[price_column] = df[price_column].str.replace('₹', '', regex=False).str.replace(',', '', regex=False)
df['discount_percentage'] = df['discount_percentage'].str.replace('%', '', regex=False)
df['rating_count'] = df['rating_count'].str.replace(',', '', regex=False)
numeric_columns = ['actual_price', 'discounted_price', 'rating', 'rating_count', 'discount_percentage']
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors='coerce')

buffer = io.StringIO()
df.info(buf=buffer)
s = buffer.getvalue()

st.text(s)
st.dataframe(df.head(1))
# =========================
# 2. Title
# =========================
st.set_page_config(page_title="Amazon Dashboard", layout="wide")
st.title("📊 Amazon Products Dashboard")

# =========================
# 3. Filters
# =========================
st.sidebar.header("Filters")

# Category
category = st.sidebar.multiselect(
    "Choose category",
    sorted(df["category"].dropna().unique())
)

# Price Range
price_filter = st.radio("Price Filter Type", ['actual_price', 'discounted_price'])

max_price_val = int(df[f"{price_filter}"].dropna().max())
min_price_val = int(df[f"{price_filter}"].dropna().min())

min_price, max_price = st.sidebar.slider(
    "Price Range",
    min_price_val,
    max_price_val,
    (min_price_val, max_price_val)
)

# Рейтинг
min_rating = st.sidebar.slider(
    "Минимальный рейтинг",
    0.0, 5.0, 3.5, 0.1
)

# Применяем фильтры
filtered_df = df[
    (df[f"{price_filter}"]>= min_price) &
    (df[f"{price_filter}"] <= max_price) &
    (df["rating"] >= min_rating)
]
if category:
    filtered_df = filtered_df[filtered_df["category"].isin(category)]

# =========================
# 4. KPI
# =========================
st.subheader("📌 Basic Metrics")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Средняя цена", f"${filtered_df[f'{price_filter}'].mean():.2f}")
col2.metric("Средний рейтинг", f"{filtered_df['rating'].mean():.2f}")
col3.metric("Средняя скидка", f"{filtered_df['discount_percentage'].mean():.1f}%")
col4.metric("Товаров", f"{filtered_df['product_id'].nunique()}")

# =========================
# 5. Визуализации
# =========================
st.subheader("📈 Analytics")

# ТОП-10 товаров по отзывам
top_products = (
    filtered_df.groupby("product_name")["rating_count"]
    .sum()
    .nlargest(10)
    .reset_index()
)
fig1 = px.bar(top_products, x="product_name", y="rating_count",
              title="ТОП-10 товаров по отзывам", text_auto=True)
fig1.update_xaxes(tickangle=45)
st.plotly_chart(fig1, use_container_width=True)

# Распределение по категориям
fig2 = px.pie(filtered_df, names="category", title="Распределение товаров по категориям")
st.plotly_chart(fig2, use_container_width=True)

# Скидка vs Рейтинг
fig3 = px.scatter(filtered_df, x="discount_percentage", y="rating",
                  size="rating_count", color="category",
                  hover_name="product_name",
                  title="Скидка vs Рейтинг")
st.plotly_chart(fig3, use_container_width=True)

# =========================
# 6. Таблица с данными
# =========================
st.subheader("📄 Данные")
st.dataframe(filtered_df)
