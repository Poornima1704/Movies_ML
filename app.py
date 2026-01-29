from flask import Flask, render_template, request, jsonify
import pandas as pd
from rapidfuzz import process, fuzz
import logging

app = Flask(__name__)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

movies = pd.read_csv('movies.csv')


for col in ['overview', 'runtime', 'vote_average', 'release_date']:
    if col in movies.columns:
        movies[col] = movies[col].fillna('N/A')


def recommend(query, n=5):

    titles = movies['title'].tolist()
    matches = process.extract(query, titles, scorer=fuzz.WRatio, limit=n)
    
    recommendations = []
    for match in matches:
        title = match[0]
        score = match[1]
        if score > 50:  # threshold for matching
            movie = movies[movies['title'] == title].iloc[0].to_dict()
            recommendations.append(movie)
    return recommendations

@app.route('/', methods=['GET', 'POST'])
def home():
    query = ''
    recommendations = []
    if request.method == 'POST':
        query = request.form.get('movie', '')
        if query:
            recommendations = recommend(query)
    return render_template('index.html', query=query, recommendations=recommendations)

@app.route('/movie/<title>')
def movie_detail(title):
    movie = movies[movies['title'] == title].iloc[0].to_dict()
    return render_template('movie_detail.html', movie=movie)

@app.route('/welcome')
def welcome():
    logger.info(f"Request received: {request.method} {request.path}")
    return jsonify({"message": "Welcome to the Flask API Service!"})

if __name__ == '__main__':
    app.run(debug=True)
