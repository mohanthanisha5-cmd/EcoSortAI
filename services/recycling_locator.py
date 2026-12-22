
import os
import requests
import streamlit as st

from pathlib import Path
from dotenv import load_dotenv
from geopy.geocoders import Nominatim

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

OVERPASS_URL = os.getenv("NEXTGIS_OVERPASS_URL")

@st.cache_data(ttl=86400, show_spinner=False)
def get_address_from_coordinates(latitude, longitude):
    geolocator = Nominatim(
        user_agent="EcoSortAI_RecyclingLocator"
    )

    try:
        location = geolocator.reverse(
            (latitude, longitude),
            exactly_one=True,
            timeout=15,
            addressdetails=True
        )

        if location:
            return location.address

        return "Address not available"

    except Exception:
        return "Address not available"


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

            # Get address details
            address = tags.get("addr:full")

            if not address:
                address_parts = [
                    tags.get("addr:housenumber"),
                    tags.get("addr:street"),
                    tags.get("addr:suburb"),
                    tags.get("addr:city"),
                    tags.get("addr:postcode"),
                ]
                address = ", ".join(
                    part for part in address_parts if part
                )

            if not address:
                address = get_address_from_coordinates(
                    lat,
                    lon
                )

            # Get accepted materials
            materials = []

            material_names = {
                "glass": "Glass",
                "plastic": "Plastic",
                "paper": "Paper",
                "cardboard": "Cardboard",
                "metal": "Metal",
                "aluminium": "Aluminium",
                "batteries": "Batteries",
                "electronics": "Electronics",
                "clothes": "Clothes",
                "green_waste": "Green Waste",
                "organic": "Organic Waste",
            }

            for key, display_name in material_names.items():
                if tags.get(f"recycling:{key}") == "yes":
                    materials.append(display_name)

            if not materials and tags.get("recycling"):
                materials.append(tags["recycling"].replace(";", ", "))

            accepted_materials = (
                ", ".join(materials)
                if materials else "Not specified"
            )

            centres.append({
                "name": tags.get("name", "Recycling Facility"),
                "type": facility_type,
                "latitude": lat,
                "longitude": lon,
                "address": address,
                "opening_hours": tags.get(
                    "opening_hours", "Not specified"
                ),
                "accepted_materials": accepted_materials
            })
        return centres

    except requests.RequestException as error:
        raise Exception(f"NextGIS connection failed: {error}")

    except ValueError as error:
        raise Exception(f"NextGIS returned invalid JSON: {error}")