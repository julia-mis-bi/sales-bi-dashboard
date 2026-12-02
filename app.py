from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sales BI Dashboard", layout="wide")


@st.cache_data
def load_data():
    csv_path = Path(__file__).parent / "data" / "sales.csv"
    return pd.read_csv(csv_path)


df = load_data()

st.title("📊 Sales BI Dashboard")

branches = st.sidebar.multiselect(
    "اختاري الفرع", df["Branch"].unique(), default=df["Branch"].unique()
)
categories = st.sidebar.multiselect(
    "اختاري الفئة", df["Category"].unique(), default=df["Category"].unique()
)

filtered = df[df["Branch"].isin(branches) & df["Category"].isin(categories)]

if filtered.empty:
    st.warning("مفيش بيانات مطابقة للفلاتر المختارة.")
    st.stop()

total_rev = filtered["Revenue"].sum()
total_prof = filtered["Profit"].sum()
margin = (total_prof / total_rev) * 100

c1, c2, c3 = st.columns(3)
c1.metric("إجمالي المبيعات", f"{total_rev:,.0f}")
c2.metric("إجمالي الربح", f"{total_prof:,.0f}")
c3.metric("نسبة الربح", f"{margin:.1f}%")

if margin < 22:
    st.warning("تنبيه: نسبة الربح أقل من 22% في الاختيارات الحالية.")
else:
    st.success("الأداء الربحي جيد ضمن الاختيارات الحالية.")

col_left, col_right = st.columns(2)

by_branch = filtered.groupby("Branch", as_index=False)["Revenue"].sum()
fig1 = px.bar(by_branch, x="Branch", y="Revenue", title="المبيعات حسب الفرع")
col_left.plotly_chart(fig1, use_container_width=True)

by_cat = filtered.groupby("Category", as_index=False)["Profit"].sum()
fig2 = px.pie(by_cat, names="Category", values="Profit", title="توزيع الربح حسب الفئة")
col_right.plotly_chart(fig2, use_container_width=True)

st.dataframe(filtered, use_container_width=True)
st.download_button(
    "تحميل البيانات المفلترة CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_sales.csv",
    mime="text/csv",
)
