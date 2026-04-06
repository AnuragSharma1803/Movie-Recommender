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
├── app.py
├── recommender.py
├── requirements.txt
├── README.md
├── assets/
└── data/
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