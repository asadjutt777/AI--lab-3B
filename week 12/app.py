from flask import Flask, request, render_template_string
import pandas as pd
import joblib
import os

app = Flask(__name__)

folder = os.path.dirname(os.path.abspath(__file__))
model_svc = joblib.load(os.path.join(folder, 'model_svc.pkl'))   # Load Model (only once)

# Text choices: the position in the list is the LabelEncoder number
choices = {
    'Major_Category': ['Arts', 'Business', 'Humanities', 'Medical', 'STEM'],
    'Primary_Use_Case': ['Copywriting/Drafting', 'Debugging/Troubleshooting', 'Direct_Answer_Generation', 'Ideation', 'Summarizing_Reading'],
    'Prompt_Engineering_Skill': ['Advanced', 'Beginner', 'Intermediate'],
    'Paid_Subscription': ['No', 'Yes'],
    'Institutional_Policy': ['Actively_Encouraged', 'Allowed_With_Citation', 'Strict_Ban'],
    'Burnout_Risk_Level': ['High', 'Low', 'Medium']
}

# Number inputs: minimum and maximum
limits = {
    'Pre_Semester_GPA': (0, 4),
    'Weekly_GenAI_Hours': (0, 40),
    'Tool_Diversity': (1, 5),
    'Traditional_Study_Hours': (0, 40),
    'Perceived_AI_Dependency': (1, 10),
    'Anxiety_Level_During_Exams': (1, 10),
    'Post_Semester_GPA': (0, 4),
    'Skill_Retention_Score': (0, 100)
}

whole = ['Tool_Diversity', 'Perceived_AI_Dependency', 'Anxiety_Level_During_Exams']
years = ['Freshman', 'Graduate', 'Junior', 'Senior', 'Sophomore']
cols = list(model_svc.feature_names_in_)   # same order as training

page = """
<!DOCTYPE html>
<html>
<head>
<title>Year of Study Prediction</title>
<style>
  body { font-family: Arial; max-width: 520px; margin: 20px auto; }
  label { display: block; margin-top: 8px; }
  input, select { width: 100%; padding: 5px; }
  button { margin-top: 12px; padding: 8px 20px; }
  .result { color: green; font-weight: bold; }
  .error { color: red; font-weight: bold; }
</style>
</head>
<body>
<h2>Year of Study Prediction</h2>
{% if error %}<p class="error">{{ error }}</p>{% endif %}
{% if result %}<p class="result">Predicted Year of Study: {{ result }} (model estimate, not guaranteed)</p>{% endif %}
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
                if i in choices:
                    if value not in choices[i]:
                        raise ValueError('Please select a valid option for ' + i)
                    data[i] = choices[i].index(value)
                else:
                    low, high = limits[i]
                    try:
                        number = float(value)
                    except ValueError:
                        raise ValueError(i + ' must be a number')
                    if not low <= number <= high:
                        raise ValueError(i + ' must be between ' + str(low) + ' and ' + str(high))
                    if i in whole and number != int(number):
                        raise ValueError(i + ' must be a whole number')
                    data[i] = number

            y_pred = model_svc.predict(pd.DataFrame([data]))
            result = years[y_pred[0]]
        except ValueError as e:
            error = str(e)

    return render_template_string(page, cols=cols, choices=choices, limits=limits,
                                  form=request.form, result=result, error=error)


if __name__ == '__main__':
    app.run()
