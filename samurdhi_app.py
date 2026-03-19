import streamlit as st
import pandas as pd
import os
import io
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

# පිටුවේ සැකසුම්
st.set_page_config(page_title="සමෘද්ධි නිලධාරී විශ්‍රාම පද්ධතිය", layout="wide")

# CSS - UI අලංකාර කිරීම
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; cursor: pointer; }
    .stButton>button:hover { background-color: #ff4b4b; color: white; }
    [data-testid="stSidebar"] { background-color: #fff9f9; }
    </style>
    """, unsafe_allow_html=True)

DB_FILE = "samurdhi_final_v10.csv"
LOGO_FILE = "logo.png"  # ඔබ සේව් කළ ලාංඡනයේ නම

# දත්ත ගොනුව පරීක්ෂාව
if not os.path.exists(DB_FILE):
    df = pd.DataFrame(columns=["Name", "NIC", "Phone", "Station", "Designation", "Retirement_Age", "DOB", "Retire_Date"])
    df.to_csv(DB_FILE, index=False, encoding='utf-8-sig')

def calculate_dates(nic, retirement_age):
    try:
        nic = str(nic).strip().upper().replace(".0", "")
        if len(nic) == 9: nic = nic + "V"
        if len(nic) == 10:
            year = "19" + nic[:2]
            days = int(nic[2:5])
        elif len(nic) == 12:
            year = nic[:4]
            days = int(nic[4:7])
        else: return "Invalid", "Invalid"
        if days > 500: days -= 500
        dob = date(int(year), 1, 1) + relativedelta(days=days-2)
        retire_date = dob + relativedelta(years=int(retirement_age))
        return dob, retire_date
    except: return "Error", "Error"

# locations.txt ගොනුව තිබේදැයි බලා එය කියවීම, නැතිනම් පෙර තිබූ ලැයිස්තුව භාවිතා කිරීම
if os.path.exists("locations.txt"):
    with open("locations.txt", "r", encoding="utf-8") as f:
        locations = [line.strip() for line in f.readlines()]
else:
    # පෙර තිබූ පුත්තලම ලැයිස්තුව (Default ලෙස)
    locations = ["Distric Office", "Anamaduwa", "Arachchikattuwa", "Chilaw", "Dankotuwa", "Kalpitiya", 
                 "Karuwalagaswewa", "Madampe", "Mahakumbukkadawala", "Mahawewa", 
                 "Mundalama", "Nattandiya", "Nawagattegama", "Pallama", "Puttalam", 
                 "Vanathavilluwa", "Wennappuwa"]

# --- Sidebar ලාංඡනය පෙන්වීම ---
if os.path.exists(LOGO_FILE):
    st.sidebar.image(LOGO_FILE, width=150)
else:
    # ලාංඡනය නැතිනම් පමණක් නම පෙන්වයි
    st.sidebar.title("🇱🇰 සමෘද්ධි පද්ධතිය")

st.sidebar.title("සමෘද්ධි නිලධාරී විශ්‍රාම පද්ධතිය")
menu = st.sidebar.radio("මෙනුව", ["Dashboard", "දත්ත ඇතුළත් කිරීම", "සියලු විස්තර", "කළමනාකරණය"])

# දත්ත කියවීම
df_main = pd.read_csv(DB_FILE, encoding='utf-8-sig')
df_main['Retire_Date'] = pd.to_datetime(df_main['Retire_Date'], errors='coerce').dt.date

# --- 1. Dashboard (දිනය අනුව පිළිවෙළට) ---
if menu == "Dashboard":
    st.title("📊 ඉදිරි විශ්‍රාමිකයන්ගේ තොරතුරු")
    if not df_main.empty:
        today = date.today()
        six_months = today + relativedelta(months=6)
        
        # දිනය අනුව පිළිවෙළට සකස් කිරීම
        upcoming = df_main[(df_main['Retire_Date'] >= today) & (df_main['Retire_Date'] <= six_months)].sort_values(by='Retire_Date')
        
        if not upcoming.empty:
            upcoming['ඉතිරි දින'] = upcoming['Retire_Date'].apply(lambda x: (x - today).days)
            st.subheader("ඉදිරි මාස 6 තුළ විශ්‍රාම යන නිලධාරීන්")
            st.table(upcoming[["Name", "Station", "Retire_Date", "ඉතිරි දින", "Phone"]])
        else:
            st.info("ඉදිරි මාස 6 තුළ විශ්‍රාමිකයන් නැත.")

# --- 2. දත්ත ඇතුළත් කිරීම ---
elif menu == "දත්ත ඇතුළත් කිරීම":
    tab1, tab2 = st.tabs(["තනි තනිව ඇතුළත් කිරීම", "ගොනුවකින් ඇතුළත් කිරීම"])
    with tab1:
        with st.form("single_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name, nic, phone = c1.text_input("නම"), c1.text_input("NIC"), c1.text_input("දුරකථන")
            station, pos, age = c2.selectbox("සේවා ස්ථානය", locations), c2.text_input("තනතුර"), c2.number_input("විශ්‍රාම වයස", 50, 70, 60)
            if st.form_submit_button("සුරකින්න"):
                dob, rd = calculate_dates(nic, age)
                if dob not in ["Invalid", "Error"]:
                    new_row = {"Name": name, "NIC": nic, "Phone": phone, "Station": station, "Designation": pos, "Retirement_Age": age, "DOB": dob, "Retire_Date": rd}
                    df_main = pd.concat([df_main, pd.DataFrame([new_row])], ignore_index=True)
                    df_main.to_csv(DB_FILE, index=False, encoding='utf-8-sig')
                    st.success("✅ දත්ත ඇතුළත් විය!")
                    st.rerun()
                else: st.error("❌ NIC පරීක්ෂා කරන්න!")

    with tab2:
        uploaded_file = st.file_uploader("CSV ගොනුව තෝරන්න", type=["csv"])
        if uploaded_file:
            try:
                content = uploaded_file.read().decode('utf-8-sig', errors='ignore')
                up_df = pd.read_csv(io.StringIO(content))
                if st.button("දත්ත ඇතුළත් කරන්න"):
                    success_count = 0
                    for _, row in up_df.iterrows():
                        u_nic = str(row.get('NIC', '')).strip()
                        if u_nic and u_nic not in df_main['NIC'].astype(str).values:
                            dob, rd = calculate_dates(u_nic, row.get('Retirement_Age', 60))
                            new_data = {"Name": row.get('Name',''), "NIC": u_nic, "Phone": row.get('Phone',''), "Station": row.get('Station',''), "Designation": row.get('Designation',''), "Retirement_Age": row.get('Retirement_Age', 60), "DOB": dob, "Retire_Date": rd}
                            df_main = pd.concat([df_main, pd.DataFrame([new_data])], ignore_index=True)
                            success_count += 1
                    df_main.to_csv(DB_FILE, index=False, encoding='utf-8-sig')
                    st.success(f"✅ නිලධාරීන් {success_count}ක් එක් කළා!")
                    st.rerun()
            except Exception as e: st.error(f"Error: {e}")

# --- 3. සියලු විස්තර ---
elif menu == "සියලු විස්තර":
    st.header("📋 සම්පූර්ණ ලේඛනය")
    st.dataframe(df_main.sort_values(by='Retire_Date'), use_container_width=True)

# --- 4. කළමනාකරණය ---
elif menu == "කළමනාකරණය":
    st.header("🛠 සංස්කරණය")
    if not df_main.empty:
        selected_nic = st.selectbox("NIC තෝරන්න", ["-- තෝරන්න --"] + df_main['NIC'].astype(str).tolist())
        if selected_nic != "-- තෝරන්න --":
            idx = df_main[df_main['NIC'].astype(str) == selected_nic].index[0]
            row = df_main.iloc[idx]
            with st.form("edit"):
                u_name = st.text_input("නම", value=row['Name'])
                u_station = st.selectbox("ස්ථානය", locations, index=locations.index(row['Station']) if row['Station'] in locations else 0)
                u_age = st.number_input("විශ්‍රාම වයස", 50, 70, int(row['Retirement_Age']))
                if st.form_submit_button("Update"):
                    dob, rd = calculate_dates(selected_nic, u_age)
                    df_main.loc[idx, ['Name', 'Station', 'Retirement_Age', 'DOB', 'Retire_Date']] = [u_name, u_station, u_age, dob, rd]
                    df_main.to_csv(DB_FILE, index=False, encoding='utf-8-sig')
                    st.success("යාවත්කාලීන විය!")
                    st.rerun()
            if st.button("මකා දමන්න"):
                df_main.drop(idx).to_csv(DB_FILE, index=False, encoding='utf-8-sig')
                st.rerun()