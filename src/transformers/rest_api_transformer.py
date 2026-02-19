from src.transformers.base_transformer import BaseTransformer
from typing import Any, Dict, List, Optional
import pandas as pd

class DictColumnTransformer(BaseTransformer):
    def __init__(self,
                 column: str,
                 drop_original: bool = True):
        self.column = column
        self.drop_original = drop_original

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Zakładając, że kolumna zawiera słowniki, rozdziela te słowniki na osobne kolumny.
        """
        column_info = df[self.column]

        normalized = pd.json_normalize(column_info)
        normalized.index = df.index
        df = df.join(normalized)

        if self.drop_original:
            df = df.drop(columns=[self.column])

        return df
    

class DateTransformer(BaseTransformer):
    def __init__(self, 
                 column_name: str):
        self.column_name = column_name

    def transform(self, 
                  df: pd.DataFrame) -> pd.DataFrame:
        """
        Zamienia kolumnę z datą na format datetime, a następnie wyciąga tylko datę (bez czasu).
        """
        df = df.copy()
        
        if self.column_name in df.columns:
            df[self.column_name] = pd.to_datetime(df[self.column_name], errors='coerce').dt.date
        else:
            print(f"Ostrzeżenie: Kolumna {self.column_name} nie istnieje w DataFrame.")
            
        return df




class NullCheckerTransformer(BaseTransformer):
    def __init__(self):
        self.null_report: dict[str, int] = {}

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Sprawdza, które kolumny zawierają wartości null i ile ich jest. Wynik jest przechowywany w atrybucie null_report.
        """
        self.null_report = df.isnull().sum()
        print(f"Znaleziono null'e w kolumnach: {self.null_report}")
        return df
    


class RatingCleanerTransformer(BaseTransformer):
    def transform(self, 
                  df: pd.DataFrame) -> pd.DataFrame:
        """
        Ujednolica format ocen, np. zamienia "7.5/10" na 7.5, "85%" na 85, itp.
        """
        df = df.copy()

        if 'imdbRating' in df.columns:
            df['imdbRating'] = pd.to_numeric(df['imdbRating'], errors='coerce')

        if 'Rotten Tomatoes' in df.columns:
            df['Rotten Tomatoes'] = df['Rotten Tomatoes'].str.replace('%', '', regex=False)
            df['Rotten Tomatoes'] = pd.to_numeric(df['Rotten Tomatoes'], errors='coerce')

        return df



class ColumnNameTransformer(BaseTransformer):
    """
    Zmienia wszystkie nazwy kolumn na małe litery.
    """
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df.columns = [col.lower().replace(" ", "_") for col in df.columns]
        return df


class StarSchemaTransformer(BaseTransformer):
    """
    Rozdziela wzbogacony DataFrame na strukturę modelu gwiazdy:
    - dim_movies (wymiar filmu)
    - dim_date (wymiar czasu na podstawie daty raportu)
    - fact_revenue (tabela faktów łącząca wszystko w całość)
    """
    def transform(self, 
                  df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        df = df.copy()

        movie_cols = ['title', 'genre', 'director', 'imdbrating', 'rotten tomatoes', 'released', 'distributor']
        existing_movie_cols = [c for c in movie_cols if c in df.columns]
        
        dim_movies = df[existing_movie_cols].drop_duplicates(subset=['title']).reset_index(drop=True)
        dim_movies['movie_id'] = dim_movies.index + 1


        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            unique_dates = pd.Series(df['date'].unique(), name='date_key')
            
            dim_date = pd.DataFrame(unique_dates)
            dim_date['year'] = dim_date['date_key'].dt.year
            dim_date['month'] = dim_date['date_key'].dt.month
            dim_date['day'] = dim_date['date_key'].dt.day
            dim_date['is_weekend'] = dim_date['date_key'].dt.weekday >= 5
        else:
            dim_date = pd.DataFrame() 

        fact_merge = pd.merge(
            df, 
            dim_movies[['title', 'movie_id']], 
            on='title', 
            how='left'
        )

        fact_cols = ['id', 'date', 'movie_id', 'revenue', 'theaters']
        existing_fact_cols = [c for c in fact_cols if c in fact_merge.columns]
        
        fact_revenue = fact_merge[existing_fact_cols].copy()
        fact_revenue.rename(columns={'date': 'date_key'}, inplace=True)

        return {
            "dim_movies": dim_movies,
            "dim_date": dim_date,
            "fact_revenue": fact_revenue
        }