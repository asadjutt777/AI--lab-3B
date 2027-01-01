from flask import Flask, request, render_template_string
import pandas as pd
import joblib
import os

app = Flask(__name__)

folder = os.path.dirname(os.path.abspath(__file__))
model = joblib.load(os.path.join(folder, 'model.pkl'))   # Load saved pipeline

choices = {
    'Pclass': ['1', '2', '3'],
    'Sex': ['male', 'female'],
    'Embarked': ['S', 'C', 'Q']
}
limits = {'Age': (0, 100), 'SibSp': (0, 10), 'Parch': (0, 10), 'Fare': (0, 600)}
cols = ['Pclass', 'Sex', 'Age', 'SibSp', 'Parch', 'Fare', 'Embarked']

page = """
<!DOCTYPE html>
<html>
<head>
<title>Titanic Survival Prediction</title>
<style>
  body { font-family: Arial; max-width: 450px; margin: 20px auto; }
  label { display: block; margin-top: 8px; }
  input, select { width: 100%; padding: 5px; }
  button { margin-top: 12px; padding: 8px 20px; }
  .result { color: green; font-weight: bold; }
  .error { color: red; font-weight: bold; }
</style>
</head>
<body>
<h2>Titanic Survival Prediction</h2>
{% if error %}<p class="error">{{ error }}</p>{% endif %}
{% if result %}<p class="result">Prediction: {{ result }} (model estimate only)</p>{% endif %}
<form method="post">
  {% for i in cols %}
    <label>{{ i }}{% if i in limits %} ({{ limits[i][0] }} to {{ limits[i][1] }}){% endif %}</label>
    {% if i in choices %}
      <select name="{{ i }}">
        {% for c in choices[i] %}
          <option {% if form.get(i) == c %}selected{% endif %}>{{ c }}</option>
        {% endfor %}
      </select>
    {% else %}
      <input type="text" name="{{ i }}" value="{{ form.get(i, '') }}">
    {% endif %}
  {% endfor %}
  <button type="submit">Predict</button>
</form>
</body>
</html>
"""


@app.route('/', methods=['GET', 'POST'])
def home():
    result = None
    error = None

    if request.method == 'POST':
        try:
            data = {}
            for i in cols:
                value = request.form.get(i, '').strip()
                if value == '':
                    raise ValueError(i + ' is missing')
                if i in choices:
                    if value not in choices[i]:
                        raise ValueError('Please select a valid option for ' + i)
                    data[i] = value
                else:
                    low, high = limits[i]
                    try:
                        data[i] = float(value)
                    except ValueError:
                        raise ValueError(i + ' must be a number')
                    if not low <= data[i] <= high:
                        raise ValueError(i + ' must be between ' + str(low) + ' and ' + str(high))
                    if i in ['SibSp', 'Parch'] and data[i] != int(data[i]):
                        raise ValueError(i + ' must be a whole number')
            data['Pclass'] = int(data['Pclass'])

            y_pred = model.predict(pd.DataFrame([data]))
            result = 'Survived' if y_pred[0] == 1 else 'Did not survive'
        except ValueError as e:
            error = str(e)

    return render_template_string(page, cols=cols, choices=choices, limits=limits,
                                  form=request.form, result=result, error=error)


if __name__ == '__main__':
    app.run()
