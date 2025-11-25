# Storm Risk Prototype

## What is Storm Risk?
Storm risk refers to the likelihood and potential impact of severe weather events (such as high winds, storms, and extreme weather) on residential properties. High storm risk can lead to property damage, power outages, and increased insurance claims.

## How Does This Prototype Work?
This prototype uses weather data (wind speed, etc.) to calculate a storm risk score for a given address or postcode. The risk score is used as a factor in the overall house weather risk analysis.

- **Input:** Dutch postal code
- **Output:** Storm risk score (0-100)
- **Data:** Open-Meteo API for historical wind data

## How to Use
1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the Streamlit app:**
   ```bash
   streamlit run storm_app.py
   ```
   - Enter a Dutch postal code to get the storm risk score and see the analysis.

## Why is Storm Risk Important?
- **Insurance:** Helps insurers assess property risk and set premiums.
- **Homeowners:** Identifies properties at higher risk from storms and wind damage.
- **Preparedness:** Encourages preventive measures for severe weather events. 