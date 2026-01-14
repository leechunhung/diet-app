# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- 1. 頁面設定 (必須在第一行) ---
st.set_page_config(page_title="我的瘦身戰情室", page_icon="🥗")

# --- 2. 資料庫管理 (CSV) ---
FILE_NAME = 'diet_data.csv'

def load_data():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=['Date', 'Weight', 'Water', 'Calories_Burned', 'Exercise_Log'])
    try:
        return pd.read_csv(FILE_NAME)
    except:
        return pd.DataFrame(columns=['Date', 'Weight', 'Water', 'Calories_Burned', 'Exercise_Log'])

def save_daily_log(weight, water, calories, exercise_note):
    df = load_data()
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 檢查今天是否已經有紀錄，有的話就更新，沒有就新增
    if today in df['Date'].values:
        df.loc[df['Date'] == today, 'Weight'] = weight
        df.loc[df['Date'] == today, 'Water'] = water
        df.loc[df['Date'] == today, 'Calories_Burned'] = calories
        df.loc[df['Date'] == today, 'Exercise_Log'] = exercise_note
    else:
        new_row = pd.DataFrame({
            'Date': [today],
            'Weight': [weight],
            'Water': [water],
            'Calories_Burned': [calories],
            'Exercise_Log': [exercise_note]
        })
        df = pd.concat([df, new_row], ignore_index=True)
    
    df.to_csv(FILE_NAME, index=False)

# --- 3. 初始化 Session State (讓按鈕點了有反應) ---
if 'water_count' not in st.session_state:
    st.session_state.water_count = 0
if 'calories_burned' not in st.session_state:
    st.session_state.calories_burned = 0
if 'exercise_log' not in st.session_state:
    st.session_state.exercise_log = ""

# --- 4. 側邊欄：個人資料設定 ---
with st.sidebar:
    st.header("👤 個人檔案")
    name = st.text_input("姓名", value="New User")
    gender = st.selectbox("性別", ["男性", "女性"])
    age = st.number_input("年齡", value=30, step=1)
    height = st.number_input("身高 (cm)", value=176, step=1)
    current_weight = st.number_input("目前體重 (kg)", value=82.45, step=0.1)
    target_weight = st.number_input("目標體重 (kg)", value=72.0, step=0.1)
    
    st.divider()
    
    # BMR & TDEE 計算 (Mifflin-St Jeor 公式)
    if gender == "男性":
        bmr = (10 * current_weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * current_weight) + (6.25 * height) - (5 * age) - 161
    
    tdee = bmr * 1.2 # 預設輕度活動
    
    st.subheader("📊 身體代謝數據")
    col_a, col_b = st.columns(2)
    col_a.metric("BMR (基礎代謝)", f"{int(bmr)}")
    col_b.metric("TDEE (總消耗)", f"{int(tdee)}")
    st.caption(f"每日建議熱量: {int(tdee - 300)} kcal (減脂期)")

# --- 5. 主畫面 ---
st.title(f"早安，{name} 🥗")
st.caption(f"今天是 {datetime.now().strftime('%Y-%m-%d')} | 持續累積好習慣！")

# 顯示核心數據卡片
col1, col2, col3 = st.columns(3)
col1.metric("目前體重", f"{current_weight} kg", f"{current_weight - target_weight:.1f} kg (距目標)", delta_color="inverse")
col2.metric("今日喝水", f"{st.session_state.water_count} cc", f"目標: {int(current_weight*35)} cc")
col3.metric("運動消耗", f"{st.session_state.calories_burned} kcal", "加油！")

st.divider()

# --- 區域 A: 喝水大作戰 ---
st.subheader("💧 喝水進度")
water_goal = int(current_weight * 35)
progress = min(st.session_state.water_count / water_goal, 1.0)
st.progress(progress)

st.write("點擊下方按鈕快速紀錄：")
w_col1, w_col2, w_col3, w_col4 = st.columns(4)

def add_water(amount):
    st.session_state.water_count += amount

with w_col1:
    if st.button("🌅 起床\n+300ml"): add_water(300)
with w_col2:
    if st.button("💻 工作\n+500ml"): add_water(500)
with w_col3:
    if st.button("🍱 午餐前\n+500ml"): add_water(500)
with w_col4:
    if st.button("🏃 運動後\n+400ml"): add_water(400)

# --- 區域 B: 運動紀錄 ---
st.subheader("🔥 運動紀錄")
e_col1, e_col2, e_col3 = st.columns([2, 1, 1])
with e_col1:
    ex_type = st.selectbox("運動項目", ["快走", "慢跑", "騎腳踏車", "重訓", "瑜珈", "超慢跑"])
with e_col2:
    ex_min = st.number_input("分鐘", min_value=0, step=10, value=30)
with e_col3:
    # 簡單卡路里估算 (METs 概算)
    mets = {"快走": 4, "慢跑": 8, "騎腳踏車": 6, "重訓": 5, "瑜珈": 3, "超慢跑": 6}
    cal_est = int(mets[ex_type] * current_weight * (ex_min/60))
    st.metric("預估消耗", f"{cal_est} kcal")

if st.button("➕ 新增運動紀錄"):
    st.session_state.calories_burned += cal_est
    st.session_state.exercise_log += f"{ex_type} {ex_min}分鐘, "
    st.success(f"已新增！消耗 {cal_est} 大卡")

# --- 區域 C: 儲存按鈕 ---
st.divider()
if st.button("💾 儲存今日所有數據 (Save Data)", type="primary"):
    save_daily_log(
        current_weight, 
        st.session_state.water_count, 
        st.session_state.calories_burned,
        st.session_state.exercise_log
    )
    st.toast("✅ 資料已成功儲存到 CSV！")

# --- 歷史圖表 (如果有資料) ---
df = load_data()
if not df.empty:
    with st.expander("📈 查看歷史體重趨勢"):
        st.line_chart(df, x='Date', y='Weight')
        st.dataframe(df)
