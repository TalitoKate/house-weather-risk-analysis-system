import requests
from pymongo import MongoClient
from bson import ObjectId
import os
from dotenv import load_dotenv
import logging


load_dotenv()
MONGODB_URI = os.getenv("MONGODB_URI")

client = MongoClient(MONGODB_URI)
db = client["MongoDB"]
storm_collection = db["storm_data"]


def get_coordinates_from_pdok(postcode: str):
    """
    Fetch coordinates for a postcode from the PDOK API.
    """
    base_url = "https://api.pdok.nl/bzk/locatieserver/search/v3_1/free"
    try:
        params = {"q": postcode, "fl": "centroide_ll", "rows": 1}
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        if not data.get("response", {}).get("docs"):
            return None

        coord_str = data["response"]["docs"][0].get("centroide_ll")
        if not coord_str:
            return None

        # Handles "POINT(lon lat)" format
        cleaned_coords = coord_str.replace("POINT", "").strip("()").split()
        if len(cleaned_coords) == 2:
            lon, lat = float(cleaned_coords[0]), float(cleaned_coords[1])
            return lat, lon

    except requests.RequestException as e:
        logging.error(f"PDOK API request failed for postcode {postcode}: {e}")
    except (ValueError, IndexError) as e:
        logging.error(f"Error parsing coordinates for postcode {postcode}: {e}")

    return None


def get_coordinates_from_postcode(postcode):
    # Always use PDOK API for coordinates
    return get_coordinates_from_pdok(postcode)


def fetch_avg_wind_from_open_meteo(lat, lon, year="2024"):
    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}&start_date={year}-01-01&end_date={year}-12-31"
        f"&daily=wind_speed_10m_max&timezone=Europe%2FAmsterdam"
    )
    response = requests.get(url)
    if response.status_code != 200:
        raise ValueError(f"API request failed with status {response.status_code}: {response.text}")

    data = response.json()
    wind_speeds = data.get("daily", {}).get("wind_speed_10m_max", [])
    if not wind_speeds:
        raise ValueError("No wind data returned for this location.")

    return sum(wind_speeds) / len(wind_speeds)


def calculate_risk_score(avg_wind):
    min_threshold = 5
    max_threshold = 25

    if avg_wind <= min_threshold:
        return 0.0
    elif avg_wind >= max_threshold:
        return 100.0

    normalized = (avg_wind - min_threshold) / (max_threshold - min_threshold)
    return round(normalized * 100, 1)


def save_storm_data(env_risk_id, avg_wind, risk_score):
    is_risk_present = risk_score >= 50
    document = {
        "environmental_risk_id": env_risk_id,
        "average_wind": avg_wind,
        "risk_score": risk_score,
        "is_risk_present": is_risk_present,
    }
    result = storm_collection.insert_one(document)
    return result.inserted_id
