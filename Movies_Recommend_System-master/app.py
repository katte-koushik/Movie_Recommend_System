import streamlit as st
import pickle
import pandas as pd
import requests

API_KEY = '3bc6e72b8fbf95004fec685ee85338da'

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl', 'rb'))
#fetching data
def fetch_movie_details(movie_id):
    try:
        url = f'https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US'
        response = requests.get(url, timeout=10)
        data = response.json()

        poster_path = data.get('poster_path')
        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "https://via.placeholder.com/300x450?text=No+Poster"

        rating = data.get('vote_average', 'N/A')
        overview = data.get('overview') or 'No overview available.'
        genres = ', '.join([genre['name'] for genre in data.get('genres', [])]) or 'Genre unknown'

        return poster_url, rating, overview, genres
    except Exception as e:
        print("Error fetching details:", e)
        return "https://via.placeholder.com/300x450?text=No+Poster", 'N/A', 'No overview available.', 'Genre unknown'

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommendations = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        title = movies.iloc[i[0]].title
        poster, rating, overview, genres = fetch_movie_details(movie_id)
        recommendations.append({
            'title': title,
            'poster': poster,
            'rating': rating,
            'overview': overview,
            'genres': genres
        })
    return recommendations

st.title('🎬 Movie Recommendation System')

selected_movie_names = st.selectbox('🎞️ Pick a movie you like:', movies['title'].values)

if st.button('Recommend'):
    results = recommend(selected_movie_names)
    cols = st.columns(5)
    for i, col in enumerate(cols):
        with col:
            st.image(results[i]['poster'])
            st.subheader(results[i]['title'])
            st.caption(f"⭐ {results[i]['rating']} | 🎭 {results[i]['genres']}")
            st.write(results[i]['overview'][:150] + '...') 
