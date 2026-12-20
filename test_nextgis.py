
import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

url = os.getenv("NEXTGIS_OVERPASS_URL")

query = """
[out:json][timeout:25];
(
    nwr(around:5000,12.9716,77.5946)
        ["amenity"="recycling"];

    nwr(around:5000,12.9716,77.5946)
        ["amenity"="waste_transfer_station"];
);
out center tags;
"""

if not url:
    print("API URL missing from .env")
else:
    try:
        response = requests.post(
            url.strip(),
            data={"data": query},
            headers={
                "User-Agent": "EcoSortAI/1.0",
                "Accept": "application/json"
            },
            timeout=60
        )

        print("Status:", response.status_code)
        print("Content type:", response.headers.get("Content-Type"))
        print("Response preview:", response.text[:500])

        if "json" in response.headers.get("Content-Type", "").lower():
            data = response.json()
            print("SUCCESS: JSON received")
            print("Facilities found:", len(data.get("elements", [])))
        else:
            print("ERROR: Server returned HTML or another non-JSON format.")

    except Exception as error:
        print("ERROR:", error)
