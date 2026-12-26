"""Download the full Hotel Booking Demand dataset (build-time only)."""
import os
import urllib.request

URLS = [
    "https://raw.githubusercontent.com/ashwinsriramoju296/t4-day06/main/data/hotel_slice.csv",
]
OUT = os.path.join(os.path.dirname(__file__), "data", "full_hotel.csv")

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for url in URLS:
        try:
            urllib.request.urlretrieve(url, OUT)
            print("saved", OUT, "from", url)
            break
        except Exception as exc:
            print("failed", url, exc)
    else:
        print("Could not download. Get the full file from:")
        print("  https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand")
        print("Save as data/full_hotel.csv")
