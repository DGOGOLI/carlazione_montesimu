import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os



def get_super(BASE_URL: str = "https://www.superenalotto.com/archivio/", year_list: list = [2026]):

    results = []

    for year in year_list:
        url = f"{BASE_URL}estrazioni-{year}"
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        draws = soup.select(".boxArchiveNumbers")

        for draw in draws:
            date = draw.select_one(".boxarchiveDate").get_text(strip=True)

            numbers = draw.select(".boxArchiveNumber")

            main = []
            jolly = None
            superstar = None

            for n in numbers:
                classes = n.get("class", [])
                text = n.get_text()

                value = int(re.findall(r"\d+", text)[0])

                if "boxArchiveNumberRed" in classes:
                    jolly = value
                elif "boxArchiveNumberstar" in classes:
                    superstar = value
                else:
                    main.append(value)

            results.append({
                "date": date,
                "numbers": main,
                "jolly": jolly,
                "superstar": superstar
            })

    super_data = pd.DataFrame(results)
    print(f"Collected {len(super_data)} extractions")
    print(super_data.head())

    return super_data

def save_data(file_name: str, df: pd.DataFrame, folder: str = "data"):

    if not os.path.exists(folder):
        os.makedirs(folder)
        print(f"Cartella '{folder}' creata.")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    full_name = f"{timestamp}_{file_name}.xlsx"
    file_path = os.path.join(folder, full_name)
    
    df.to_excel(file_path, index=False)

# super_data = get_super(year_list=[2025, 2026])
# save_data(file_name = "prova", df = super_data)