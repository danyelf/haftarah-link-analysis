#!/usr/bin/env python3
"""Download Sefaria links dataset from official GitHub repository."""
import requests
import csv
from pathlib import Path

def download_sefaria_links():
    """Download all Sefaria links files (links0.csv through links12.csv)."""
    base_url = "https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/links/links{}.csv"
    data_dir = Path("data")

    print("Downloading Sefaria links files from GitHub...")
    print("This may take several minutes...")

    downloaded_files = []

    # Download all numbered links files (0-12)
    for i in range(13):
        url = base_url.format(i)
        output_path = data_dir / f"links{i}.csv"

        print(f"\nDownloading links{i}.csv...")
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()

            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            downloaded_files.append(output_path)
            print(f"  ✓ Saved to {output_path}")

        except requests.exceptions.RequestException as e:
            print(f"  ✗ Failed to download links{i}.csv: {e}")

    print(f"\n{'='*60}")
    print(f"Downloaded {len(downloaded_files)} files")

    # Quick validation on first file
    if downloaded_files:
        print(f"\nValidating first file: {downloaded_files[0]}")
        with open(downloaded_files[0], 'r') as f:
            reader = csv.DictReader(f)
            first_row = next(reader)
            print(f"Columns: {list(first_row.keys())}")
            print(f"Sample record: {first_row}")

if __name__ == "__main__":
    download_sefaria_links()
