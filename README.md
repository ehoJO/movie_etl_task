# Movie Insights ETL & Analytics Pipeline

Projekt w ramach zadania rekrutacyjnego, integrujący dane finansowe z box office z metadanymi filmowymi z OMDb API. 


# Architektura Projektu

1.  **Extract**: Pobieranie danych z plików CSV oraz asynchroniczne odpytywanie OMDb API z mechanizmem cache'owania.
2.  **Transform**: Wieloetapowy proces czyszczenia (normalizacja dat, obsługa braków etc) oraz konwersja do Modelu Gwiazdy (Star Schema).
3.  **Load**: Zautomatyzowany zapis przetworzonych tabel wymiarów i faktów (pliki CSV gotowe do analizy).


# Użyte technologie

- **Język**: Python 3.14.3
- **Biblioteki**: Pandas, Requests, Plotly
- **Dashboard**: Streamlit
- **Architektura**: Object-Oriented Programming (OOP), Model Gwiazdy (Star Schema)


# Struktura projektu
```
├── data/
│   ├── input/              # Surowe pliki wejściowe
│   ├── model_files/        # Tabele Fact i Dim 
│   └── dim_movies_cache.csv # Cache zapytań API (oszczędność limitów)
├── src/
│   ├── extractors/         # Klasy do pobierania danych (API, CSV)
│   ├── transformers/       # Czyszczenie danych
│   └── loaders/            # Eksport danych do plików
├── tests/        
│   ├── extractors/         # Folder do testowania ekstraktorów (obecnie pusty)
│   ├── transformers/       # Folder do testowania transformatorów (obecnie pusty)
│   └── loaders/            # Folder do testowania loaderów (obecnie pusty)            
├── main.ipynb              # Skrypt uruchamiający cały proces ETL
├── __init__.py              
├── dashboard.py            # Aplikacja Streamlit
└── requirements.txt        # Zależności projektu
├── pyproject.toml          # Konfiguracja zależności i projektu (Poetry)
├── poetry.lock             # Zamrożone wersje bibliotek 
├── .gitignore              # Pliki ignorowane przez Git
```

# Model Danych (Star Schema)

Zaimplementowany model składa się z:
- **fact_revenue**: Fakty biznesowe - przychód, liczba kin
- **dim_movies**: Dane odnośnie filmów (reżyser, gatunek, oceny)
- **dim_date**: Rozszeszony wymiar czasu (flaga weekendu)


# Uruchamianie

1. Klonowanie repozytorium:
git clone 
cd movie-etl-project


2. Instalacja zależności:
pip install -r requirements.txt

3. Klucz API:
W chwili obecnej kod bazuje na moim kluczu.

4. Uruchomienie ETL:
Należy uruchomić po kolei wszystkie komórki notatnika.

5. Uruchomienie dashboardu:
streamlit run dashboard.py



# Funkcjonalności i założenia:
1. Ponieważ API obsługuje tylko 1.000 zapytań na dobę, ładowanie danych z API obsługuje wychwytywanie błędu przekroczenia limitu oraz zapisuje zdobyte do tego momentu informacje w pliku dim_movies_cache.csc. Dzięki temu w momencie uruchomienia extractora, po wykorzystaniu limitu, kod będzie dalej funkcjonował ze zdobytymi informacjami. 
W momencie odświeżenia limitu od nowa, extractor wczyta poprzednie 1.000 filmów i dołoży kolejne 1.000.

Aby uzyskać już w pierwszej iteracji 1.000 zapytań najważniejsze informacje, extractor przyjmuje filmy do wyszukiwania zaczynając od tych z największych dochodem.

2. Transformatory umożliwiają automatyczne czyszczenie danych - ujednolicanie systemu ocen, obsługiwanie formatu dat, obsługiwanie snake_case'a oraz sprawdzanie nulli.

3. Dashboard skupia się na analizie generowanego przez wyszukiwane filmy/rok produkcji filmu produkcje. 
<img width="1876" height="793" alt="image" src="https://github.com/user-attachments/assets/b16477cb-52e4-48e3-9680-e1416a53015d" />


Joanna Chołołowicz
