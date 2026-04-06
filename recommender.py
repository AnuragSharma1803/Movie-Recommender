import pandas as pd
import numpy as np
import faiss
from sklearn.preprocessing import normalize

class MovieRecommender:

    def __init__(self):

        self.df = pd.read_csv("data/tmdb_movies_10k.csv")

        self.embeddings = np.load("data/final_embeddings.npy").astype('float32')

        self.index = faiss.read_index("data/faiss_index.bin")

        self.text = normalize(
            np.load("data/text_embeddings.npy").astype('float32')
        )

        self.image = normalize(
            np.load("data/image_embeddings.npy").astype('float32')
        )

        self.genre = normalize(
            np.load("data/genre_vectors.npy").astype('float32')
        )

        # fast lookup dictionary
        self.title_to_idx = {
            title.lower():i
            for i,title in enumerate(self.df["title"])
        }

        self.titles = self.df["title"].tolist()


    def recommend(self, movie_titles, top_k=5, candidate_pool=300):

        indices = []

        for title in movie_titles:

            title = title.lower()

            if title in self.title_to_idx:

                indices.append(self.title_to_idx[title])


        if len(indices)==0:
            return None


        query_vector = self.embeddings[indices].mean(axis=0).reshape(1,-1)

        # candidate_pool = 100
        candidate_pool = max(300, top_k * 20)

        scores, neighbors = self.index.search(
            query_vector,
            candidate_pool + len(indices)
        )


        results = []
        sim_scores = []


        for score, idx in zip(scores[0], neighbors[0]):

            if idx not in indices:

                results.append(idx)

                sim_scores.append(float(score))


            if len(results)==top_k:
                break


        result_df = self.df.iloc[results].copy()

        result_df["similarity"] = sim_scores

        reasons = []
        contrib = []

        for idx in results:

            sims = []

            for input_idx in indices:

                sim = np.dot(
                    self.embeddings[idx],
                    self.embeddings[input_idx]
                )

                sims.append(sim)

            best_i = np.argmax(sims)

            best_input_idx = indices[best_i]

            text_sim = np.dot(
                self.text[idx],
                self.text[best_input_idx]
            ) * 0.5

            image_sim = np.dot(
                self.image[idx],
                self.image[best_input_idx]
            ) * 0.3

            genre_sim = np.dot(
                self.genre[idx],
                self.genre[best_input_idx]
            ) * 0.2

            total = text_sim + image_sim + genre_sim

            text_p = text_sim/total*100
            image_p = image_sim/total*100
            genre_p = genre_sim/total*100

            best_score = float(sims[best_i])

            percent = max(0, min(100, best_score * 100))
            best_movie = self.titles[best_input_idx]

            reasons.append(f"{percent:.1f}% similar to {best_movie}")

            contrib.append(
                f"Text {text_p:.0f}% | Image {image_p:.0f}% | Genre {genre_p:.0f}%"
            )

        result_df["reason"] = reasons
        result_df["contribution"] = contrib

        return result_df[
            ["title","year","vote_average","genres","poster_url","similarity","reason","contribution"]
        ]