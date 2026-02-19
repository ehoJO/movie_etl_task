import streamlit as st
import pandas as pd
import plotly.express as px
import os


st.set_page_config(page_title="Movie Search & Analytics", layout="wide")

@st.cache_data
def load_data():
    path = "data/model_files/"

    dim_movies = pd.read_csv(os.path.join(path, "dim_movies.csv"))
    dim_date = pd.read_csv(os.path.join(path, "dim_date.csv"))
    fact_revenue = pd.read_csv(os.path.join(path, "fact_revenue.csv"))
    
    df = fact_revenue.merge(dim_movies, on="movie_id")
    df = df.merge(dim_date, on="date_key")
    
    df['date_key'] = pd.to_datetime(df['date_key'])
    df['release_year'] = pd.to_datetime(df['released'], errors='coerce').dt.year
    
    return df

try:
    df = load_data()

    st.title("🔍 Movie Search & Financial Insights")

    col_search, col_year = st.columns([2, 1])

    with col_search:
        search_query = st.text_input("Wyszukaj film po tytule:", placeholder="np. Titanic...")

    with col_year:
        min_year = int(df['release_year'].min())
        max_year = int(df['release_year'].max())
        selected_year_range = st.slider("Filtruj po roku wydania:", min_year, max_year, (min_year, max_year))


    mask = (df['release_year'] >= selected_year_range[0]) & (df['release_year'] <= selected_year_range[1])
    if search_query:
        mask = mask & (df['title'].str.contains(search_query, case=False, na=False))
    
    filtered_df = df[mask]


    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Liczba wyświetlonych filmów", filtered_df['movie_id'].nunique())
    c2.metric("Suma przychodów (wybrane)", f"${filtered_df['revenue'].sum():,.0f}")
    c3.metric("Średnie kina", f"{filtered_df['theaters'].mean():.0f}")

    # --- WYKRES LINIOWY (Średni przychód w czasie) ---
    st.subheader("Średni przychód w czasie (Trend liniowy)")
    
    
    time_data = filtered_df.groupby('date_key')['revenue'].mean().reset_index().sort_values('date_key')
    time_data['moving_avg'] = time_data['revenue'].rolling(window=7).mean() # 7-dniowa średnia krocząca

    fig_line = px.line(time_data, x='date_key', y='moving_avg', 
                       labels={'moving_avg': 'Średni Przychód (7-dniowa krocząca)', 'date_key': 'Data'},
                       template="plotly_dark", line_shape="linear")
    st.plotly_chart(fig_line, use_container_width=True)

    # --- TOP 10 (Stale na dole) ---
    st.divider()
    st.subheader("🏆 Top 10 Najbardziej Dochodowych Filmów (w wybranym zakresie)")
    
    top_10 = filtered_df.groupby('title')['revenue'].sum().sort_values(ascending=False).head(10).reset_index()
    
    fig_bar = px.bar(top_10, x='revenue', y='title', orientation='h', 
                     color='revenue', color_continuous_scale='Viridis',
                     labels={'revenue': 'Suma przychodów', 'title': 'Tytuł'})
    fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_bar, use_container_width=True)

except Exception as e:
    st.error(f"Coś poszło nie tak. Upewnij się, że dane Gold są poprawne. Błąd: {e}")