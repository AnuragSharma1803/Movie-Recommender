# Movie Recommender System

## Overview
This project is a multimodal movie recommendation system that suggests similar movies based on multiple features like genre, text descriptions, and movie posters.

## Features
- Genre based similarity
- Text embedding similarity
- Poster image similarity
- Weighted hybrid recommendation
- Streamlit UI interface

## Technologies Used
- Python
- Streamlit
- Scikit-learn
- Transformers
- Torch
- Pandas
- NumPy

## Project Structure

```
Movie-Recommender/
│
├── app.py                     # Streamlit UI application
├── recommender.py             # Recommendation engine logic
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .gitignore
│
├── assets/
│   └── styles.css             # UI styling
│
├── data/                      # ML artifacts and processed data
│   ├── tmdb_movies_10k.csv
│   ├── final_embeddings.npy
│   ├── text_embeddings.npy
│   ├── image_embeddings.npy
│   ├── genre_vectors.npy
│   ├── genre_classes.npy
│   └── faiss_index.bin
```
## Installation

1. Clone repository:
git clone YOUR_REPO_LINK

2. Go to project folder:
cd Movie-Recommender

3. Create virtual environment:
python -m venv venv

4. Activate environment:
venv\Scripts\activate

5. Install dependencies:
pip install -r requirements.txt

## Running the project

streamlit run app.py

## Future Improvements
- Larger dataset integration (TMDB full dataset)
- Deep learning based similarity
- User rating personalization
- Better UI improvements

## Author
Anurag Sharma