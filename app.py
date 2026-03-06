import streamlit as st
import pandas as pd
import plotly.express as px
from graphviz import Digraph
import os
from datetime import datetime

# إعدادات الصفحة
st.set_page_config(page_title="نظام شجرة العائلة الذكي", layout="wide")

# دالة لتحميل البيانات
def load_data():
    if os.path.exists('family_data.csv'):
        return pd.read_csv('family_data.csv')
    return pd.DataFrame(columns=['ID', 'الاسم', 'الجنس', 'تاريخ_الميلاد', 'المهنة', 'المؤهل', 'الأب'])

# دالة لحفظ البيانات
def save_data(df):
    df.to_csv('family_data.csv', index=False)

df = load_data()

st.title("🌳 نظام إدارة وإحصائيات شجرة العائلة")

# القائمة الجانبية لإدخال البيانات
st.sidebar.header("إضافة فرد جديد")
with st.sidebar.form("family_form", clear_on_submit=True):
    name = st.text_input("الاسم الرباعي")
    gender = st.selectbox("الجنس", ["ذكر", "أنثى"])
    dob = st.date_input("تاريخ الميلاد", min_value=datetime(1900, 1, 1))
    job = st.text_input("المهنة")
    edu = st.selectbox("المؤهل الأكاديمي", ["دكتوراه", "ماجستير", "بكالوريوس", "دبلوم", "ثانوي", "أخرى"])
    
    # قائمة الآباء المتاحين للربط
    parent_options = ["لا يوجد (عميد العائلة)"] + df['الاسم'].tolist()
    parent = st.selectbox("اسم الأب (للالتحاق بالشجرة)", parent_options)
    
    submitted = st.form_submit_button("إضافة للعائلة")
    
    if submitted and name:
        new_id = len(df) + 1
        new_member = {
            'ID': str(new_id),
            'الاسم': name,
            'الجنس': gender,
            'تاريخ_الميلاد': str(dob),
            'المهنة': job,
            'المؤهل': edu,
            'الأب': parent
        }
        df = pd.concat([df, pd.DataFrame([new_member])], ignore_index=True)
        save_data(df)
        st.success(f"تمت إضافة {name} بنجاح!")

# تقسيم الشاشة لتبويبات
tab1, tab2, tab3 = st.tabs(["📊 الإحصائيات", "🌿 شجرة العائلة", "🔍 البحث والبيانات"])

with tab1:
    st.header("إحصائيات العائلة")
    if not df.empty:
        col1, col2, col3 = st.columns(3)
        col1.metric("إجمالي الأفراد", len(df))
        col2.metric("عدد الذكور", len(df[df['الجنس'] == 'ذكر']))
        col3.metric("عدد الإناث", len(df[df['الجنس'] == 'أنثى']))
        
        c1, c2 = st.columns(2)
        with c1:
            fig_job = px.pie(df, names='المهنة', title="توزيع المهن")
            st.plotly_chart(fig_job)
        with c2:
            fig_edu = px.pie(df, names='المؤهل', title="المؤهلات العلمية")
            st.plotly_chart(fig_edu)
    else:
        st.info("لا توجد بيانات لعرض الإحصائيات حالياً.")

with tab2:
    st.header("المخطط الهيكلي للشجرة")
    if not df.empty:
        dot = Digraph(comment='Family Tree')
        dot.attr(rankdir='TB', size='8,8')
        
        for i, row in df.iterrows():
            color = "lightblue" if row['الجنس'] == 'ذكر' else "lightpink"
            dot.node(row['الاسم'], row['الاسم'], style='filled', color=color)
            if row['الأب'] != "لا يوجد (عميد العائلة)":
                dot.edge(row['الأب'], row['الاسم'])
        
        st.graphviz_chart(dot)
    else:
        st.info("ابدأ بإضافة أفراد العائلة لتظهر الشجرة هنا.")

with tab3:
    st.header("قاعدة البيانات الكاملة")
    st.dataframe(df, use_container_width=True)