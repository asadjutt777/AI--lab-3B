from flask import Flask, request, render_template_string
import pandas as pd
import joblib
import os
app = Flask(__name__)
# files app.py wale folder se load hon gi
folder = os.path.dirname(os.path.abspath(__file__))
data = pd.read_csv(os.path.join(folder, 'anime-processed.csv'))
model = joblib.load(os.path.join(folder, 'anime_model.pkl'))
data['prediction'] = model.predict(data[['genres', 'type', 'episodes']])   # 1 = liked
def tokenize(text):
words = []
for word in text.lower().split(','):
if word.strip() != '':
words.append(word.strip())
return words
all_genres = []
for genres in data['genres']:
for genre in tokenize(genres):
if genre not in all_genres and genre != 'hentai':
all_genres.append(genre)
all_genres.sort()
def recommend(favourite, watched):
points = {}
watched_ids = []
watched_titles = []
errors = []
for name in tokenize(watched):
english = data['title_english'].fillna('').str.lower()
found = data[(data['title'].str.lower() == name) | (english == name)]
if len(found) == 0:
message = 'Ye anime nahi mila: ' + name
similar = data[data['title'].str.lower().str.contains(name, regex=False)]
if len(similar) > 0:
message += ' (Bhai kahna khya chahty ho?: ' + ', '.join(similar['title'].head(3)) + ')'
errors.append(message)
else:
watched_ids.append(found.iloc[0]['mal_id'])
watched_titles.append(found.iloc[0]['title'].lower())
for genre in tokenize(found.iloc[0]['genres']):
points[genre] = 1
for genre in tokenize(favourite):
if genre in all_genres:
points[genre] = 2
else:
errors.append(genre +':is name ki koi genre nhi hai ')
if len(points) == 0:
errors.append('Dekh bhai, koi genre ya anime to likh de, warna mai kya recommend karu?')
return [], errors
result = data[~data['mal_id'].isin(watched_ids)].copy()
# watched anime ke sequels ko bhi hata dena
for title in watched_titles:
result = result[~result['title'].str.lower().str.startswith(title)]
result['match'] = result['genres'].apply(lambda x: sum(points.get(g, 0) for g in tokenize(x)))
result = result[result['match'] > 0]
result = result[~result['genres'].str.contains('Hentai')]
result = result.sort_values(['match', 'prediction', 'score'], ascending=False)
return result.head(5).to_dict('records'), errors
page = """
Anime Recommendation System
Anime Recommendation System
Favourite genres (use comma(,) for sepration)
Watched anime (use comma(,) for sepration)
Recommend
Genres: {{ genres }}
{% for e in errors %}
{{ e }}
{% endfor %}
{% if results %}
Title
Genres
Type
Score
{% for r in results %}
{{ r.title }}
{{ r.genres }}
{{ r.type }}
{{ r.score }}
{% endfor %}
{% endif %}
"""
@app.route('/', methods=['GET', 'POST'])
def home():
favourite = ''
watched = ''
results = []
errors = []
if request.method == 'POST':
favourite = request.form.get('favourite', '').strip()
watched = request.form.get('watched', '').strip()
results, errors = recommend(favourite, watched)
return render_template_string(page, favourite=favourite, watched=watched, results=results,
errors=errors, genres=', '.join(all_genres))
if __name__ == '__main__':
app.run()