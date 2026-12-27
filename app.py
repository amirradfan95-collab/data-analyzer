import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="محلل البيانات", layout="wide")
st.title("📊 محلل البيانات")
file = st.file_uploader("ارفع ملف Excel أو CSV", type=["xlsx", "xls", "csv"])

if file:
    df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)
    df.columns = [str(c).strip() for c in df.columns]
    st.success(f"تم التحميل: {len(df)} صف، {len(df.columns)} عمود")
    st.dataframe(df.head(20))
    cols = st.multiselect("اختر الأعمدة", list(df.columns), default=list(df.columns))

    if st.button("🧹 تنظيف الفراغات والنقاط"):
        before = len(df)
        for c in cols:
            df[c] = df[c].astype(str).str.strip()
        df = df[~df[cols].isin(["", ".", "nan", "None"]).any(axis=1)]
        st.session_state["df"] = df
        st.info(f"حذف {before - len(df)} صف، المتبقي {len(df)}")

    work = st.session_state.get("df", df)
    num_cols = [c for c in cols if pd.to_numeric(work[c], errors="coerce").notna().mean() > 0.5]

    if num_cols:
        numeric = work[num_cols].apply(pd.to_numeric, errors="coerce")
        st.subheader("الإحصاء الوصفي")
        st.dataframe(numeric.describe().T)
        st.subheader("رسم بياني")
        chart_col = st.selectbox("اختر عموداً للرسم", num_cols)
        st.line_chart(numeric[chart_col].dropna())

    buffer = io.BytesIO()
    work.to_excel(buffer, index=False)
    st.download_button("⬇️ تنزيل البيانات Excel", buffer.getvalue(), "بيانات_معالجة.xlsx")
