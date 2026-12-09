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

DEFAULT_EV_DATA = [
    {"model_adi": "Özel Giriş (Manuel)", "battery_usable_kwh": 60.0, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Togg T10X V2 Uzun Menzil", "battery_usable_kwh": 88.5, "max_ac_kw": 11.0, "max_dc_kw": 180.0},
    {"model_adi": "Togg T10X V2 Standart Menzil", "battery_usable_kwh": 52.4, "max_ac_kw": 11.0, "max_dc_kw": 150.0},
    {"model_adi": "Tesla Model Y RWD", "battery_usable_kwh": 60.0, "max_ac_kw": 11.0, "max_dc_kw": 170.0},
    {"model_adi": "Hyundai Ioniq 5 (77.4 kWh)", "battery_usable_kwh": 77.4, "max_ac_kw": 11.0, "max_dc_kw": 240.0},
    {"model_adi": "Renault Megane E-Tech EV60", "battery_usable_kwh": 60.0, "max_ac_kw": 22.0, "max_dc_kw": 130.0},
]


def load_ev_data(uploaded_file=None) -> pd.DataFrame:
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)
    try:
        return pd.read_csv("ev_models.csv")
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
    uploaded_csv = st.file_uploader("Open-EV-Data CSV Yükle (Opsiyonel)", type=["csv"])
    df_ev = load_ev_data(uploaded_csv)

    selected_model = st.selectbox("Araç Modeli Seçin", df_ev["model_adi"].tolist())
    model_row = df_ev[df_ev["model_adi"] == selected_model].iloc[0]

    st.header("2. Şarj ve Tesisat Parametreleri")
    battery_kwh = st.number_input(
        "Batarya Kapasitesi (kWh)",
        min_value=10.0,
        max_value=250.0,
        value=float(model_row["battery_usable_kwh"]),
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