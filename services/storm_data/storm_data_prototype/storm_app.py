import streamlit as st
from weather_logic import (
    get_coordinates_from_postcode,
    fetch_avg_wind_from_open_meteo,
    calculate_risk_score,
    save_storm_data
)
import pandas as pd

st.set_page_config(page_title="Storm Risk Evaluation", layout="centered")
st.title("🏠 House Weather Risk Score (Storm)")

postcode = st.text_input("Enter Dutch postal code (e.g., 7448 RA):")

if postcode:
    try:
        lat, lon = get_coordinates_from_postcode(postcode)
        st.write(f"📍 Coordinates for {postcode.upper()}: lat `{lat}`, lon `{lon}`")

        avg_wind = fetch_avg_wind_from_open_meteo(lat, lon)

        risk_score = calculate_risk_score(avg_wind)

        st.metric("Risk Score", f"{risk_score}/100")
        st.write(f"🌬️ Average max wind speed in 2024: `{avg_wind:.2f}` m/s")

        if risk_score < 30:
            st.success("✅ Low storm risk: No immediate precautions needed.")
        elif risk_score < 70:
            st.warning("⚠️ Moderate risk: Review tree placement or panel security.")
        else:
            st.error("🚨 High storm risk: Consider structural weatherproofing.")

        try:
            environmental_risk_id = "661c4f1f4ab2bfeae8c3d0a1"  
            doc_id = save_storm_data(environmental_risk_id, avg_wind, risk_score)
            st.caption(f"✅ Data saved to MongoDB with ID: `{doc_id}`")
        except Exception as db_err:
            st.warning(f"⚠️ Risk score calculated, but DB insert failed: {db_err}")

    except Exception as e:
        st.error(f"❌ Error processing input: {e}")
