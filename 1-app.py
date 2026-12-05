# MR X - Universal Data Analyzer
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="MR X", page_icon="❌", layout="wide")

st.markdown("<h1 style='text-align:center; color:#FFD700; font-size:70px;'>MR X ❌</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align:center;'>ارفع أي ملف Excel أو CSV .. واختار العمود اللي عايز تحلله</h3>", unsafe_allow_html=True)
st.divider()

file = st.file_uploader("📂 ارفع الملف هنا", type=["csv", "xlsx"])

if file is not None:
    try:
        if file.name.lower().endswith(".csv"):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
    except Exception as e:
        st.error(f"في مشكلة في الملف: {e}")
        st.stop()

    if df.empty:
        st.warning("الملف فاضي")
        st.stop()

    # تنظيف تلقائي
    before = len(df)
    df = df.dropna(how='all').drop_duplicates()
    df.columns = [str(c).strip() for c in df.columns]
    after = len(df)

    if df.empty:
        st.warning("الملف فاضي بعد التنظيف")
        st.stop()

    st.success(f"✅ MR X قرأ الملف: {after} صف | {len(df.columns)} عمود")
    st.info(f"🧹 نضفت {before - after} صف فاضي ومكرر تلقائي")

    num_cols = df.select_dtypes(include='number').columns.tolist()
    cat_cols = df.select_dtypes(include='object').columns.tolist()

    # داشبورد
    st.subheader("📊 لوحة MR X")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("إجمالي الصفوف", len(df))
    c2.metric("عدد الأعمدة", len(df.columns))
    c3.metric("أعمدة أرقام", len(num_cols))
    c4.metric("أعمدة نصية", len(cat_cols))

    # اختيار العمود
    st.subheader("🎯 اختار العمود اللي عايز تحلله")
    main_col = None
    cat_col = None
    if num_cols:
        main_col = st.selectbox("العمود الرقمي", num_cols)
    else:
        st.warning("مفيش أعمدة أرقام في الملف، الرسوم محتاجة عمود رقمي")
    if cat_cols:
        cat_col = st.selectbox("عمود التقسيم (اختياري)", ["بدون"] + cat_cols)
        if cat_col == "بدون":
            cat_col = None

    if main_col:
        st.subheader(f"🔢 أهم الأرقام في {main_col}")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("المتوسط", round(df[main_col].mean(), 2))
        m2.metric("أعلى قيمة", df[main_col].max())
        m3.metric("أقل قيمة", df[main_col].min())
        m4.metric("المجموع", round(df[main_col].sum(), 2))

        # رسوم بيانية
        st.subheader("📈 الرسوم التلقائية")
        if cat_col:
            col_a, col_b = st.columns(2)
            with col_a:
                fig1 = px.bar(df.head(20), x=cat_col, y=main_col, title=f"{main_col} حسب {cat_col}", color_discrete_sequence=["#FFD700"])
                st.plotly_chart(fig1, use_container_width=True)
            with col_b:
                pie_df = df[df[main_col] > 0].head(20)
                if not pie_df.empty:
                    fig2 = px.pie(pie_df, names=cat_col, values=main_col, title="التوزيع")
                    st.plotly_chart(fig2, use_container_width=True)
                else:
                    st.info("مفيش قيم موجبة كفاية لرسم التوزيع")

        other_num = [c for c in num_cols if c != main_col]
        if other_num:
            fig3 = px.scatter(df, x=main_col, y=other_num[0], title=f"العلاقة بين {main_col} و {other_num[0]}", color_discrete_sequence=["#FFD700"])
            st.plotly_chart(fig3, use_container_width=True)

        fig4 = px.histogram(df, x=main_col, title=f"توزيع {main_col}", color_discrete_sequence=["#FFD700"])
        st.plotly_chart(fig4, use_container_width=True)

        # اسأل MR X
        st.divider()
        st.subheader("🤖 اسأل MR X بالعربي")
        q = st.text_input("اكتب سؤالك.. مثلا: ايه أعلى حاجة؟ / ايه المتوسط؟ / ايه أقل حاجة؟")
        if q:
            q_low = q.lower()
            if any(w in q_low for w in ["اعلى", "أعلى", "اكتر", "أكتر", "اكبر", "أكبر", "احسن", "أحسن"]):
                row = df.loc[df[main_col].idxmax()]
                st.success(f"🏆 أعلى واحد في {main_col} هو: {row.to_dict()}")
            elif any(w in q_low for w in ["اقل", "أقل", "اصغر", "أصغر"]):
                row = df.loc[df[main_col].idxmin()]
                st.success(f"📉 أقل واحد في {main_col} هو: {row.to_dict()}")
            elif any(w in q_low for w in ["متوسط", "معدل"]):
                st.success(f"📊 متوسط {main_col} = {df[main_col].mean():.2f}")
            elif any(w in q_low for w in ["مجموع", "اجمالي", "إجمالي"]):
                st.success(f"🧮 مجموع {main_col} = {df[main_col].sum():.2f}")
            else:
                st.warning("جرب تكتب: أعلى / أقل / متوسط / مجموع")

    # الجدول والتقرير
    st.divider()
    st.subheader("📋 البيانات كاملة")
    st.dataframe(df, use_container_width=True)
    csv_data = df.to_csv(index=False).encode('utf-8-sig')
    st.download_button("📥 نزل تقرير MR X", csv_data, "MR_X_Report.csv", "text/csv")

else:
    st.warning("👆 ارفع ملف الأول عشان MR X يبدأ الشغل")
    st.info("جرب بأي ملف عندك: مبيعات، درجات، كورسات، أي حاجة")
