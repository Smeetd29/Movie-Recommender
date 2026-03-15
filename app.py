import pickle
import streamlit as st
import requests
import pandas as pd

API_KEY = "8265bd1679663a7ea12ac168da84d2e8"

st.set_page_config(page_title="Movie Recommender", layout="wide")

# ---------- Load Data ----------
movies = pickle.load(open('movie_list.pkl','rb'))
similarity = pickle.load(open('similarity.pkl','rb'))

# Convert release_date if column exists
if 'release_date' in movies.columns:
    movies['release_date'] = pd.to_datetime(movies['release_date'], errors='coerce')

# ---------- Poster ----------
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
    data = requests.get(url).json()
    poster_path = data.get('poster_path')
    if poster_path:
        return "https://image.tmdb.org/t/p/w500/" + poster_path
    return ""

# ---------- Recommendation ----------
def recommend(movie):
    index = movies[movies['title']==movie].index[0]

    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x:x[1]
    )

    recommendations = []

    for i in distances[1:21]:

        movie_data = movies.iloc[i[0]]

        recommendations.append({
            "title": movie_data.title,
            "movie_id": movie_data.movie_id,
            "similarity": i[1],
            "rating": movie_data.get("vote_average",0),
            "release_date": movie_data.get("release_date",None),
            "overview": movie_data.get("overview",""),
            "genres": movie_data.get("genres","")
        })

    return recommendations

# ---------- Title ----------
st.title("🎬 Movie Recommender System")

# ---------- Movie Selection ----------
movie_list = movies['title'].values

selected_movie = st.selectbox(
    "Search for a movie",
    movie_list
)

# ---------- Sort Buttons ----------
if "sort_type" not in st.session_state:
    st.session_state.sort_type = "Similarity"

b1,b2,b3,b4 = st.columns(4)

with b1:
    if st.button("Similarity"):
        st.session_state.sort_type = "Similarity"

with b2:
    if st.button("Rating"):
        st.session_state.sort_type = "Rating"

with b3:
    if st.button("Newest"):
        st.session_state.sort_type = "Newest"

with b4:
    if st.button("Oldest"):
        st.session_state.sort_type = "Oldest"

st.write(f"Sorting by: **{st.session_state.sort_type}**")

# ---------- Button ----------
if st.button("Show Recommendation"):

    movie_data = movies[movies['title']==selected_movie].iloc[0]

    # ---------- Selected Movie Box ----------
    st.markdown("## Selected Movie")

    colA, colB = st.columns([1,3])

    with colA:
        poster = fetch_poster(movie_data.movie_id)
        if poster:
            st.image(poster)

    with colB:
        st.subheader(movie_data.title)
        st.write(f"⭐ Rating: **{movie_data.get('vote_average','N/A')}**")
        st.write(f"🎭 Genres: **{movie_data.get('genres','N/A')}**")

        overview = movie_data.get("overview","")
        if isinstance(overview,list):
            overview = " ".join(overview)

        st.write("📖 Overview")
        st.write(overview)

    st.markdown("---")

    # ---------- Recommendations ----------
    recommendations = recommend(selected_movie)

    sort_option = st.session_state.sort_type

    if sort_option == "Rating":
        recommendations.sort(key=lambda x:x["rating"],reverse=True)

    elif sort_option == "Newest":
        recommendations.sort(key=lambda x:x["release_date"] if x["release_date"] is not None else pd.Timestamp.min, reverse=True)

    elif sort_option == "Oldest":
        recommendations.sort(key=lambda x:x["release_date"] if x["release_date"] is not None else pd.Timestamp.max)

    else:
        recommendations.sort(key=lambda x:x["similarity"],reverse=True)

    st.subheader("Recommended Movies")

    # ---------- Grid ----------
    cols = st.columns(5)

    for i,movie in enumerate(recommendations[:20]):

        with cols[i%5]:

            poster = fetch_poster(movie["movie_id"])

            if poster:
                st.image(poster)

            st.write(movie["title"])
            st.write(f"⭐ {movie['rating']}")

            if movie["release_date"] is not None:
                st.write(movie["release_date"].year)