import streamlit as st
from recommender import MovieRecommender

st.set_page_config(layout="wide")

@st.cache_resource
def load_model():
    return MovieRecommender()

recommender = load_model()
def load_css():

    with open("./assets/styles.css") as f:

        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )
load_css()

st.title("Multimodal Movie Recommender")

st.write("Content-based recommendation using text, poster and genre similarity")

def reset_filters():

    st.session_state.year_filter = (
        st.session_state.min_year,
        st.session_state.max_year
    )

    st.session_state.rating_filter = 5

    st.session_state.topk = 5

    st.session_state.page = 0

    st.session_state.movie_select = []

    st.session_state.sort_option = "Popularity"
    if "results" in st.session_state:
        del st.session_state.results

st.sidebar.header("Filters")

min_year = int(recommender.df["year"].min())
max_year = int(recommender.df["year"].max())

st.session_state.min_year = min_year
st.session_state.max_year = max_year

if "year_filter" not in st.session_state:
    st.session_state.year_filter = (min_year, max_year)

if "rating_filter" not in st.session_state:
    st.session_state.rating_filter = 5

if "topk" not in st.session_state:
    st.session_state.topk = 5


st.sidebar.subheader("Year")

year_range = st.sidebar.slider(
    "Year range",
    min_year,
    max_year,
    st.session_state.year_filter,
    key="year_filter"
)

st.sidebar.subheader("Quality")

min_rating = st.sidebar.slider(
    "Minimum rating",
    0,
    10,
    st.session_state.rating_filter,
    key="rating_filter"
)

sort_option = st.sidebar.selectbox(
    "Sort movies by",
    ["Rating","Popularity","Alphabetical"],
    key="sort_option",
    index=1
)

top_k = st.sidebar.selectbox(
    "Number of recommendations",
    [5,10,15],
    key="topk"
)

filtered_count = recommender.df[
    (recommender.df["year"] >= year_range[0]) &
    (recommender.df["year"] <= year_range[1]) &
    (recommender.df["vote_average"] >= min_rating)
].shape[0]

percent = filtered_count / len(recommender.df) * 100

st.sidebar.caption(
    f"Matching movies: {filtered_count} ({percent:.0f}%)"
)

st.sidebar.button(
    "Reset filters 🔄",
    use_container_width=True,
    on_click=reset_filters
)


st.sidebar.divider()

st.sidebar.caption(f"Movies in dataset: {len(recommender.df)}")

st.sidebar.caption(
    f"Year span: {min_year} - {max_year}"
)

# ---------- FILTERED MOVIE POOL ----------
filtered_movies_df = recommender.df[
    (recommender.df["year"] >= year_range[0]) &
    (recommender.df["year"] <= year_range[1]) &
    (recommender.df["vote_average"] >= min_rating)
].copy()

if sort_option == "Alphabetical":

    filtered_movies_df = filtered_movies_df.sort_values(
        "title",
        key=lambda x: x.str.lower()
    )

elif sort_option == "Rating":

    filtered_movies_df = filtered_movies_df.sort_values(
        "vote_average",
        ascending=False
    )

elif sort_option == "Popularity":

    filtered_movies_df = filtered_movies_df.sort_values(
        "popularity",
        ascending=False
    )


# Create display names
filtered_movies_df["display"] = (
    filtered_movies_df["title"]
    + " (" + filtered_movies_df["year"].astype(str) + ")"
    + "   ⭐ " + filtered_movies_df["vote_average"].round(1).astype(str)
    + "   🔥 " + filtered_movies_df["popularity"].round(0).astype(int).astype(str)
)

display_list = filtered_movies_df["display"].tolist()


# Preserve previous selections safely
if "selected_movies" not in st.session_state:
    st.session_state.selected_movies = []


selected_display = st.multiselect(
    "Select movies",
    display_list,
    key="movie_select",
    placeholder="Search movies you watched and enjoyed..."
)


# Map display → title
selected_movies = [
    d.rsplit(" (",1)[0]
    for d in selected_display
]


st.session_state.selected_movies = selected_movies


# ---------- SELECTED MOVIE PREVIEW ----------
if len(selected_movies) > 0:

    st.subheader("Selected Movies")

    cols_per_row = 5

    cols = st.columns(5, gap="large")

    for i, title in enumerate(selected_movies):

        movie_row = recommender.df[
            recommender.df["title"]==title
        ].iloc[0]

        with cols[i % cols_per_row]:

            st.image(
                movie_row["poster_url"],
                width=140
            )

            st.caption(title)
    if len(selected_movies) > 5:
        st.caption("Showing first 5 selected movies")

# ---------- RECOMMEND BUTTON ----------
if st.button("Recommend"):

    if len(selected_movies)==0:

        st.warning("Select at least one movie")

    else:

        st.session_state.page = 0

        raw_results = recommender.recommend(
            selected_movies,
            top_k=top_k
        )

        filtered = raw_results[
            (raw_results["year"] >= year_range[0]) &
            (raw_results["year"] <= year_range[1]) &
            (raw_results["vote_average"] >= min_rating)
        ]

        if filtered.empty:

            st.session_state.results = None

            st.warning(
                "No recommendations match current filters. Try relaxing filters."
            )

        else:

            if len(filtered) < top_k:

                st.info(
                    f"Only {len(filtered)} movies match filters. Showing best available."
                )

            st.session_state.results = filtered.nlargest(
                top_k,
                "similarity"
            )



# ---------- DISPLAY RESULTS (PERSISTENT) ----------
if "results" in st.session_state and st.session_state.results is not None:

    results = st.session_state.results

    st.markdown("### Recommended Movies")

    cols_per_row = 5

    if "page" not in st.session_state:
        st.session_state.page = 0

    total = len(results)

    pages = (total - 1) // cols_per_row + 1

    start = st.session_state.page * cols_per_row

    end = start + cols_per_row

    display = results.iloc[start:end]


    # ---------- NAVIGATION ----------
    nav1, nav2, nav3 = st.columns([1,2,1])

    with nav1:

        if st.button("⬅", use_container_width=True):

            if st.session_state.page > 0:

                st.session_state.page -= 1

                st.rerun()

    with nav2:

        st.markdown(
                    f"<center>Page {st.session_state.page+1} / {pages}</center>",
                    unsafe_allow_html=True
                )

    with nav3:

        if st.button("➡", use_container_width=True):

            if st.session_state.page < pages-1:

                st.session_state.page += 1

                st.rerun()


    st.write("")


    # ---------- MOVIE GRID ----------
    cols = st.columns(cols_per_row, gap="large")

    for i, (_, row) in enumerate(display.iterrows()):

        with cols[i]:

            st.image(row["poster_url"], width=180)

            st.markdown(
                f"<div style='height:60px'><b>{row['title']}</b></div>",
                unsafe_allow_html=True
            )

            st.write(f"⭐ {row['vote_average']:.1f}")

            st.write(
                f"Similarity: {row['similarity']*100:.1f}%"
            )

            genres = row["genres"].replace(
                "[",""
            ).replace(
                "]",""
            ).replace(
                "'",""
            )

            st.caption(genres)

            st.write(row["reason"])

            st.caption(
                "Contribution: " + row["contribution"]
            )
            if st.button(
                "View Details",
                key=f"details_{i}"
            ):

                st.session_state.selected_movie = row["title"]
    if "selected_movie" in st.session_state:

        movie_data = recommender.df[
            recommender.df["title"] ==
            st.session_state.selected_movie
        ].iloc[0]

        st.divider()

        st.subheader(movie_data["title"])

        col1, col2 = st.columns([1,2])

        with col1:

            st.image(
                movie_data["poster_url"],
                width=250
            )

        with col2:

            st.write(f"⭐ {movie_data['vote_average']}")

            st.write(f"Year: {movie_data['year']}")

            genres = movie_data["genres"].replace(
                "[",""
            ).replace(
                "]",""
            ).replace(
                "'",""
            )

            st.write(genres)

            st.write(movie_data["overview"])

            if st.button("Close Details"):

                del st.session_state.selected_movie

                st.rerun()

