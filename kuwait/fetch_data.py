"""Download the full NASA C-MAPSS dataset (build-time only; not needed at run time)."""
import os
import urllib.request

URLS = [
    "https://raw.githubusercontent.com/ashwinsriramoju296/t4-day06/main/data/cmapss_slice.csv",
]
OUT = os.path.join(os.path.dirname(__file__), "data", "full_cmapss.csv")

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
        print("  https://www.kaggle.com/datasets/behrad3d/nasa-cmaps")
        print("  https://ti.arc.nasa.gov/tech/dash/groups/pcoe/prognostic-data-repository/")
        print("Save as data/full_cmapss.csv")
