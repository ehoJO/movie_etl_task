from src.extractors.base_extractor import BaseExtractor, timing
from typing import Any, Dict, List, Optional
import requests
import pandas as pd
import os



class RestAPIExtractor(BaseExtractor):
    def __init__(self, 
                api_key: str, 
                base_url: str,
                session: requests.Session | None = None):
        self.api_key = api_key
        self.base_url = base_url
        self.session = session or requests.Session()


    def _get(self, params=None):
        if params is None:
            params = {}
        params["apikey"] = self.api_key 
        response = self.session.get(self.base_url, params=params)
        response.raise_for_status()
        return response.json()


    @timing
    def extract(self, 
                titles: List[str], 
                columns: List[str], 
                cache_file: str = "data/dim_movies_cache.csv") -> pd.DataFrame:
        """
        Pobiera dane o filmach z API OMDb na podstawie listy tytułów. 
        Wykorzystuje lokalny cache, aby uniknąć ponownych zapytań dla już przetworzonych tytułów. 
        Zwraca DataFrame z danymi o filmach.
        """
        
        if os.path.exists(cache_file):
            df_cache = pd.read_csv(cache_file)
            processed_titles = set(df_cache['Title'].tolist()) 
        else:
            df_cache = pd.DataFrame()
            processed_titles = set()

        titles_to_query = [t for t in titles if t not in processed_titles]
        
        entities = []
        calls_made = 0
        limit = 1000 

        for title in titles_to_query:
            if calls_made >= limit:
                print("Osiągnięto lokalny bezpiecznik (1000 zapytań).")
                break
            
            try:
                data = self._get(params={"t": title})
                calls_made += 1
                
                if data.get("Response") == "False":
                    error_msg = data.get("Error", "")
                    
                    if error_msg == "Request limit reached!":
                        print("STOP: Wyczerpano dzienny limit API OMDb. Zapisuję postęp i kończę.")
                        break 

                    entities.append({"Title": title, "Response": "False", "API_Status": "Not Found"})
                    print(f"Nie znaleziono: {title}")

                else:
                    data["API_Status"] = "Found"
                    entities.append(data)

            except Exception as e:
                print(f"Błąd połączenia przy tytule {title}: {e}")
                break 

        if entities:
            df_new = self.collect_entities_dataframe(entities, columns)
            df_final = pd.concat([df_cache, df_new], ignore_index=True).drop_duplicates(subset=['Title'])
            df_final.to_csv(cache_file, index=False)
            print(f"Zapisano postęp. Łączna baza: {len(df_final)} filmów.")
            return df_final
        
        return df_cache



    @timing
    def collect_entities_dataframe(self, 
                                   entities: List[Dict], 
                                   columns: List[str]) -> pd.DataFrame:
        """
        Przyjmuje listę encji zwróconych przez API oraz listę kolumn do wyciągnięcia.
        Zwraca DataFrame z wybranymi kolumnami. Obsługuje specjalnie pole "Rotten Tomatoes", które jest zagnieżdżone w "Ratings".
        """
        rows = []
        for entity in entities:
            row = {"Title": entity.get("Title")}
            
            for col in columns:
                if col == "Title":
                    continue
                
                if col == "Rotten Tomatoes":
                    ratings = entity.get("Ratings", [])
                    rt_value = "N/A"
                    for r in ratings:
                        if r.get("Source") == "Rotten Tomatoes":
                            rt_value = r.get("Value")
                            break
                    row["Rotten Tomatoes"] = rt_value
                
                else:
                    row[col] = entity.get(col, "N/A")
            
            rows.append(row)
            
        return pd.DataFrame(rows)