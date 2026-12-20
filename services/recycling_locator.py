
import os
import requests
import streamlit as st

from pathlib import Path
from dotenv import load_dotenv
from geopy.geocoders import Nominatim

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

OVERPASS_URL = os.getenv("NEXTGIS_OVERPASS_URL")


def get_coordinates(place_name):
    geolocator = Nominatim(
        user_agent="EcoSortAI_RecyclingLocator"
    )

    try:
        location = geolocator.geocode(
            place_name,
            timeout=20
        )

        if location:
            return location.latitude, location.longitude

        return None

    except Exception as error:
        print("Location error:", error)
        return None


@st.cache_data(ttl=300, show_spinner=False)
def find_recycling_centres(latitude, longitude, radius=30000):

    if not OVERPASS_URL:
        raise Exception("NextGIS URL missing from .env")

    query = f"""
    [out:json][timeout:25];
    (
        nwr(around:{radius},{latitude},{longitude})
            ["amenity"="recycling"];

        nwr(around:{radius},{latitude},{longitude})
            ["amenity"="waste_transfer_station"];
    );
    out center tags;
    """

    try:
        response = requests.post(
            OVERPASS_URL.strip(),
            data={"data": query},
            headers={
                "User-Agent": "EcoSortAI/1.0",
                "Accept": "application/json"
            },
            timeout=60
        )

        response.raise_for_status()

        if "json" not in response.headers.get(
            "Content-Type", ""
        ).lower():
            raise Exception(
                "NextGIS returned HTML instead of JSON. "
                "Check the terminal for the full server response."
            )
        try:
            data = response.json()
        except ValueError as error:
            raise ValueError(
                f"Invalid JSON response from NextGIS: {error}"
            )

        centres = []

        for item in data.get("elements", []):

            tags = item.get("tags", {})

            if "lat" in item:
                lat = item["lat"]
                lon = item["lon"]
            elif "center" in item:
                lat = item["center"]["lat"]
                lon = item["center"]["lon"]
            else:
                continue

            facility_type = tags.get("amenity", "recycling")

            centres.append({
                "name": tags.get("name", "Recycling Facility"),
                "type": facility_type,
                "latitude": lat,
                "longitude": lon,
                "address": tags.get(
                    "addr:full", "Address not available"
                ),
                "opening_hours": tags.get(
                    "opening_hours", "Not specified"
                ),
                "accepted_materials": tags.get(
                    "recycling", "Not specified"
                )
            })

        return centres

    except requests.RequestException as error:
        raise Exception(f"NextGIS connection failed: {error}")

    except ValueError as error:
        raise Exception(f"NextGIS returned invalid JSON: {error}")
