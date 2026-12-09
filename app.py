import math
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="EV AC/DC Şarj Süresi ve Kablo Kesit Hesaplayıcı",
    page_icon="⚡",
    layout="wide"
)

STANDARD_SECTIONS = [2.5, 4.0, 6.0, 10.0, 16.0]
RHO_CU = 0.0175
EFFICIENCY = 0.90
MAX_DROP_PCT = 3.0

# Genişletilmiş elektrikli araç veri tabanı (model_adi, battery_usable_kwh, max_ac_kw, max_dc_kw)
DEFAULT_EV_DATA = [
    {"model_adi": "Özel Giriş (Manuel)", "battery_usable_kwh": 60.0, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Togg T10X V1/V2 Standart Menzil", "battery_usable_kwh": 52.4, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Togg T10X V2 Uzun Menzil", "battery_usable_kwh": 88.5, "max_ac_kw": 11.0, "max_dc_kw": 180.0},
    {"model_adi": "Togg T10F Standart Menzil", "battery_usable_kwh": 52.4, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Togg T10F Uzun Menzil", "battery_usable_kwh": 88.5, "max_ac_kw": 11.0, "max_dc_kw": 180.0},
    {"model_adi": "Tesla Model 3 Highland RWD", "battery_usable_kwh": 57.5, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Tesla Model 3 Long Range AWD", "battery_usable_kwh": 75.0, "max_ac_kw": 11.0, "max_dc_kw": 250.0},
    {"model_adi": "Tesla Model 3 Performance", "battery_usable_kwh": 75.0, "max_ac_kw": 11.0, "max_dc_kw": 250.0},
    {"model_adi": "Tesla Model Y RWD", "battery_usable_kwh": 60.0, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Tesla Model Y Long Range AWD", "battery_usable_kwh": 75.0, "max_ac_kw": 11.0, "max_dc_kw": 250.0},
    {"model_adi": "Tesla Model Y Performance", "battery_usable_kwh": 75.0, "max_ac_kw": 11.0, "max_dc_kw": 250.0},
    {"model_adi": "Hyundai Ioniq 5 (58 kWh)", "battery_usable_kwh": 58.0, "max_ac_kw": 11.0, "max_dc_kw": 175.0},
    {"model_adi": "Hyundai Ioniq 5 (77.4 kWh)", "battery_usable_kwh": 77.4, "max_ac_kw": 11.0, "max_dc_kw": 240.0},
    {"model_adi": "Hyundai Ioniq 6 (53 kWh)", "battery_usable_kwh": 53.0, "max_ac_kw": 11.0, "max_dc_kw": 175.0},
    {"model_adi": "Hyundai Ioniq 6 (77.4 kWh)", "battery_usable_kwh": 77.4, "max_ac_kw": 11.0, "max_dc_kw": 239.0},
    {"model_adi": "Hyundai Kona Electric (48.4 kWh)", "battery_usable_kwh": 48.4, "max_ac_kw": 11.0, "max_dc_kw": 74.0},
    {"model_adi": "Hyundai Kona Electric (65.4 kWh)", "battery_usable_kwh": 65.4, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Kia EV6 Standard Range (58 kWh)", "battery_usable_kwh": 58.0, "max_ac_kw": 11.0, "max_dc_kw": 175.0},
    {"model_adi": "Kia EV6 Long Range (77.4 kWh)", "battery_usable_kwh": 77.4, "max_ac_kw": 11.0, "max_dc_kw": 239.0},
    {"model_adi": "Kia EV9 Long Range AWD (99.8 kWh)", "battery_usable_kwh": 99.8, "max_ac_kw": 11.0, "max_dc_kw": 210.0},
    {"model_adi": "Kia Niro EV (64.8 kWh)", "battery_usable_kwh": 64.8, "max_ac_kw": 11.0, "max_dc_kw": 77.0},
    {"model_adi": "Volkswagen ID.3 Pro (58 kWh)", "battery_usable_kwh": 58.0, "max_ac_kw": 11.0, "max_dc_kw": 120.0},
    {"model_adi": "Volkswagen ID.3 Pro S (77 kWh)", "battery_usable_kwh": 77.0, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Volkswagen ID.4 Pro (77 kWh)", "battery_usable_kwh": 77.0, "max_ac_kw": 11.0, "max_dc_kw": 135.0},
    {"model_adi": "Volkswagen ID.7 Pro (77 kWh)", "battery_usable_kwh": 77.0, "max_ac_kw": 11.0, "max_dc_kw": 175.0},
    {"model_adi": "Renault Megane E-Tech EV40", "battery_usable_kwh": 40.0, "max_ac_kw": 22.0, "max_dc_kw": 85.0},
    {"model_adi": "Renault Megane E-Tech EV60", "battery_usable_kwh": 60.0, "max_ac_kw": 22.0, "max_dc_kw": 130.0},
    {"model_adi": "Renault Scenic E-Tech (87 kWh)", "battery_usable_kwh": 87.0, "max_ac_kw": 22.0, "max_dc_kw": 150.0},
    {"model_adi": "BYD Atto 3 (60.5 kWh)", "battery_usable_kwh": 60.5, "max_ac_kw": 11.0, "max_dc_kw": 88.0},
    {"model_adi": "BYD Dolphin (44.9 kWh)", "battery_usable_kwh": 44.9, "max_ac_kw": 7.4, "max_dc_kw": 60.0},
    {"model_adi": "BYD Dolphin (60.5 kWh)", "battery_usable_kwh": 60.5, "max_ac_kw": 11.0, "max_dc_kw": 88.0},
    {"model_adi": "BYD Seal RWD (82.5 kWh)", "battery_usable_kwh": 82.5, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "BYD Seal AWD Excellence (82.5 kWh)", "battery_usable_kwh": 82.5, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "MG4 Electric Standard (51 kWh)", "battery_usable_kwh": 50.8, "max_ac_kw": 6.6, "max_dc_kw": 88.0},
    {"model_adi": "MG4 Electric Comfort (64 kWh)", "battery_usable_kwh": 61.7, "max_ac_kw": 11.0, "max_dc_kw": 135.0},
    {"model_adi": "MG4 Electric Luxury (64 kWh)", "battery_usable_kwh": 61.7, "max_ac_kw": 11.0, "max_dc_kw": 135.0},
    {"model_adi": "MG ZS EV Long Range (72.6 kWh)", "battery_usable_kwh": 68.3, "max_ac_kw": 11.0, "max_dc_kw": 92.0},
    {"model_adi": "BMW iX1 eDrive20 (64.7 kWh)", "battery_usable_kwh": 64.7, "max_ac_kw": 11.0, "max_dc_kw": 130.0},
    {"model_adi": "BMW iX3 (74 kWh)", "battery_usable_kwh": 74.0, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "BMW i4 eDrive40 (81.5 kWh)", "battery_usable_kwh": 81.5, "max_ac_kw": 11.0, "max_dc_kw": 205.0},
    {"model_adi": "BMW i5 eDrive40 (81.2 kWh)", "battery_usable_kwh": 81.2, "max_ac_kw": 11.0, "max_dc_kw": 205.0},
    {"model_adi": "Mercedes-Benz EQA 250+ (70.5 kWh)", "battery_usable_kwh": 70.5, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Mercedes-Benz EQB 250+ (70.5 kWh)", "battery_usable_kwh": 70.5, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Mercedes-Benz EQE 350+ (89 kWh)", "battery_usable_kwh": 89.0, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Mercedes-Benz EQS 450+ (107.8 kWh)", "battery_usable_kwh": 107.8, "max_ac_kw": 11.0, "max_dc_kw": 200.0},
    {"model_adi": "Audi Q4 e-tron 45 (77 kWh)", "battery_usable_kwh": 77.0, "max_ac_kw": 11.0, "max_dc_kw": 135.0},
    {"model_adi": "Audi Q8 e-tron 50 (89 kWh)", "battery_usable_kwh": 89.0, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Audi Q8 e-tron 55 (106 kWh)", "battery_usable_kwh": 106.0, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Porsche Taycan Performance Battery (79.2 kWh)", "battery_usable_kwh": 79.2, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Porsche Taycan Performance Battery Plus (93.4 kWh)", "battery_usable_kwh": 93.4, "max_ac_kw": 11.0, "max_dc_kw": 270.0},
    {"model_adi": "Peugeot e-208 (50 kWh)", "battery_usable_kwh": 46.3, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Peugeot e-2008 (54 kWh)", "battery_usable_kwh": 50.8, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Peugeot e-3008 Long Range (96.9 kWh)", "battery_usable_kwh": 96.9, "max_ac_kw": 11.0, "max_dc_kw": 160.0},
    {"model_adi": "Opel Corsa Electric (51 kWh)", "battery_usable_kwh": 48.1, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Opel Mokka Electric (54 kWh)", "battery_usable_kwh": 50.8, "max_ac_kw": 11.0, "max_dc_kw": 100.0},
    {"model_adi": "Fiat 500e (42 kWh)", "battery_usable_kwh": 37.3, "max_ac_kw": 11.0, "max_dc_kw": 85.0},
    {"model_adi": "Volvo EX30 Single Motor Extended Range (69 kWh)", "battery_usable_kwh": 64.0, "max_ac_kw": 11.0, "max_dc_kw": 153.0},
    {"model_adi": "Volvo XC40 Recharge Twin Motor (78 kWh)", "battery_usable_kwh": 75.0, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Volvo C40 Recharge Twin Motor (78 kWh)", "battery_usable_kwh": 75.0, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Skoda Enyaq iV 80 (82 kWh)", "battery_usable_kwh": 77.0, "max_ac_kw": 11.0, "max_dc_kw": 135.0},
    {"model_adi": "Cupra Born (58 kWh)", "battery_usable_kwh": 58.0, "max_ac_kw": 11.0, "max_dc_kw": 120.0},
    {"model_adi": "Cupra Born (77 kWh)", "battery_usable_kwh": 77.0, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Mini Cooper SE Electric (54.2 kWh)", "battery_usable_kwh": 49.5, "max_ac_kw": 11.0, "max_dc_kw": 95.0},
    {"model_adi": "Dacia Spring Electric (26.8 kWh)", "battery_usable_kwh": 26.8, "max_ac_kw": 6.6, "max_dc_kw": 30.0},
    {"model_adi": "Leapmotor T03 (37.3 kWh)", "battery_usable_kwh": 37.3, "max_ac_kw": 6.6, "max_dc_kw": 48.0},
    {"model_adi": "Chery Omoda 5 EV (61 kWh)", "battery_usable_kwh": 61.0, "max_ac_kw": 9.9, "max_dc_kw": 110.0},
    {"model_adi": "Skywell ET5 LR (72 kWh)", "battery_usable_kwh": 71.9, "max_ac_kw": 11.0, "max_dc_kw": 80.0},
    {"model_adi": "Seres 3 (53.6 kWh)", "battery_usable_kwh": 53.6, "max_ac_kw": 6.6, "max_dc_kw": 60.0},
]


def normalize_ev_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    rename_map = {}

    for col in df.columns:
        low = col.strip().lower()
        if col in ["model_adi", "battery_usable_kwh", "max_ac_kw", "max_dc_kw"]:
            continue
        if any(k in low for k in ["model", "vehicle", "name", "car"]):
            rename_map[col] = "model_adi"
        elif any(k in low for k in ["battery", "kwh", "usable", "capacity"]):
            rename_map[col] = "battery_usable_kwh"
        elif "ac" in low and ("kw" in low or "max" in low or "charge" in low):
            rename_map[col] = "max_ac_kw"
        elif "dc" in low and ("kw" in low or "max" in low or "fast" in low or "charge" in low):
            rename_map[col] = "max_dc_kw"

    df = df.rename(columns=rename_map)

    if "model_adi" not in df.columns:
        df["model_adi"] = [f"Araç {i + 1}" for i in range(len(df))]
    if "battery_usable_kwh" not in df.columns:
        df["battery_usable_kwh"] = 60.0
    if "max_ac_kw" not in df.columns:
        df["max_ac_kw"] = 11.0
    if "max_dc_kw" not in df.columns:
        df["max_dc_kw"] = 150.0

    df["model_adi"] = df["model_adi"].astype(str).str.strip()
    for num_col in ["battery_usable_kwh", "max_ac_kw", "max_dc_kw"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    df = df.dropna(subset=["model_adi", "battery_usable_kwh"])
    df = df[df["model_adi"] != ""]
    df["max_ac_kw"] = df["max_ac_kw"].fillna(11.0)
    df["max_dc_kw"] = df["max_dc_kw"].fillna(150.0)

    return df[["model_adi", "battery_usable_kwh", "max_ac_kw", "max_dc_kw"]].drop_duplicates(subset=["model_adi"])


def load_ev_data(uploaded_file=None) -> pd.DataFrame:
    if uploaded_file is not None:
        raw_df = pd.read_csv(uploaded_file)
        return normalize_ev_df(raw_df)
    try:
        raw_df = pd.read_csv("ev_models.csv")
        return normalize_ev_df(raw_df)
    except FileNotFoundError:
        return pd.DataFrame(DEFAULT_EV_DATA)


def calculate_current_and_voltage(power_kw: float, mode: str, dc_voltage: float = 400.0):
    power_w = power_kw * 1000.0
    if mode == "AC Tek Faz (230V)":
        voltage = 230.0
        current = power_w / voltage
        phase_factor = 2.0
    elif mode == "AC Üç Faz (400V)":
        voltage = 400.0
        current = power_w / (math.sqrt(3.0) * voltage)
        phase_factor = math.sqrt(3.0)
    else:
        voltage = dc_voltage
        current = power_w / voltage
        phase_factor = 2.0
    return current, voltage, phase_factor


def recommend_cable_section(current_a: float, length_m: float, voltage_v: float, phase_factor: float):
    results = []
    selected_section = None
    for section in STANDARD_SECTIONS:
        v_drop = (phase_factor * length_m * current_a * RHO_CU) / section
        v_drop_pct = (v_drop / voltage_v) * 100.0
        is_ok = v_drop_pct <= MAX_DROP_PCT
        results.append({
            "Kesit (mm²)": section,
            "Gerilim Düşümü (V)": round(v_drop, 2),
            "Gerilim Düşümü (%)": round(v_drop_pct, 2),
            "≤ %3 Uygun mu?": "Evet ✅" if is_ok else "Hayır ❌"
        })
        if is_ok and selected_section is None:
            selected_section = section
    return selected_section, pd.DataFrame(results)


st.title("⚡ EV AC/DC Şarj Süresi ve Kablo Kesit Hesaplayıcı")
st.caption("IEC 60364-7-722 gerilim düşümü (%3 sınırı) ve %90 şarj verimi esas alınmıştır.")

with st.sidebar:
    st.header("1. Araç ve Veri Kaynağı")
    uploaded_csv = st.file_uploader("Ek CSV Dosyası Yükle (Opsiyonel)", type=["csv"])
    df_ev = load_ev_data(uploaded_csv)

    selected_model = st.selectbox("Araç Modeli Seçin", df_ev["model_adi"].tolist())
    model_row = df_ev[df_ev["model_adi"] == selected_model].iloc[0]

    st.header("2. Şarj ve Tesisat Parametreleri")
    default_kwh = float(model_row["battery_usable_kwh"])
    max_kwh_limit = max(250.0, math.ceil(default_kwh / 10.0) * 10.0)
    battery_kwh = st.number_input(
        "Batarya Kapasitesi (kWh)",
        min_value=1.0,
        max_value=max_kwh_limit,
        value=min(default_kwh, max_kwh_limit),
        step=0.5
    )

    soc_start, soc_target = st.slider(
        "Hedef Dolum Aralığı (% SoC)",
        min_value=0,
        max_value=100,
        value=(20, 80),
        step=5
    )

    charge_type = st.radio("Şarj Tipi", ["AC Şarj", "DC Hızlı Şarj"])

    if charge_type == "AC Şarj":
        charger_kw = st.selectbox("Şarj Gücü (kW)", [3.7, 11.0, 22.0], index=1)
        mode = "AC Tek Faz (230V)" if charger_kw == 3.7 else "AC Üç Faz (400V)"
        dc_voltage = 400.0
    else:
        charger_kw = st.slider("DC Şarj Gücü (kW)", min_value=60.0, max_value=150.0, value=120.0, step=5.0)
        mode = "DC"
        dc_voltage = st.number_input("DC Nominal Gerilim (V)", min_value=200.0, max_value=900.0, value=400.0, step=10.0)

    cable_length_m = st.number_input("Kablo Mesafesi (metre)", min_value=1.0, max_value=500.0, value=25.0, step=1.0)

soc_delta = max(0, soc_target - soc_start)
energy_needed_kwh = battery_kwh * (soc_delta / 100.0)
effective_power_kw = charger_kw * EFFICIENCY
duration_hours = energy_needed_kwh / effective_power_kw if effective_power_kw > 0 else 0.0
total_minutes = round(duration_hours * 60)
hours_part = total_minutes // 60
minutes_part = total_minutes % 60

current_a, nominal_v, phase_factor = calculate_current_and_voltage(charger_kw, mode, dc_voltage)
recommended_mm2, table_df = recommend_cable_section(current_a, cable_length_m, nominal_v, phase_factor)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Alınan Enerji", f"{energy_needed_kwh:.2f} kWh")
col2.metric("Tahmini Şarj Süresi", f"{hours_part} sa {minutes_part} dk")
col3.metric("Hesaplanan Akım", f"{current_a:.1f} A")
col4.metric(
    "Önerilen Bakır Kesit",
    f"{recommended_mm2:.1f} mm²" if recommended_mm2 else "16 mm² Aşıldı!"
)

st.divider()
st.subheader("Kablo Kesit Analizi (IEC 60364-7-722 Gerilim Düşümü Kontrolü)")

if recommended_mm2 is not None:
    st.success(
        f"**{cable_length_m:.0f} m** mesafe ve **{current_a:.1f} A** akım için **%{MAX_DROP_PCT:.0f}** gerilim düşümü sınırını sağlayan en küçük standart bakır kesit **{recommended_mm2:.1f} mm²**'dir."
    )
else:
    st.error(
        "Seçilen mesafe ve akım değerinde **16 mm²** kesit dahi **%3** gerilim düşümü sınırını aşmaktadır. Kablo mesafesini kısaltın veya altyapıyı gözden geçirin."
    )

st.dataframe(table_df, use_container_width=True, hide_index=True)