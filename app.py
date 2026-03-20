from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import joblib
import re

app = Flask(__name__)
CORS(app)  # ← allows Chrome extension to call your API

model = joblib.load('phishing_model.pkl')

# ── your existing feature extractor (unchanged) ──────────────────────────────
def extract_features(url):
    return [[
        len(url),
        url.count('.'),
        url.count('-'),
        url.count('/'),
        url.count('@'),
        sum(c.isdigit() for c in url),
        1 if url.startswith('https') else 0,
        1 if re.search(r'\d+\.\d+\.\d+\.\d+', url) else 0,
        1 if 'login' in url.lower() else 0,
        1 if 'verify' in url.lower() else 0,
        1 if 'secure' in url.lower() else 0,
        1 if 'account' in url.lower() else 0,
        url.count('.') - 1,
        1 if len(url) > 75 else 0,
    ]]

# ── your existing web page route (unchanged) ─────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    url = ''
    if request.method == 'POST':
        url = request.form['url']
        features = extract_features(url)
        prediction = model.predict(features)[0]
        result = 'PHISHING' if prediction == 1 else 'LEGITIMATE'
    return render_template('index.html', result=result, url=url)

# ── NEW: API route for the Chrome extension ───────────────────────────────────
@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    url = data.get('url', '')

    if not url:
        return jsonify({'error': 'No URL provided'}), 400

    features = extract_features(url)
    prediction = model.predict(features)[0]
    is_phishing = bool(prediction == 1)

    return jsonify({
        'url': url,
        'is_phishing': is_phishing,
        'result': 'PHISHING' if is_phishing else 'LEGITIMATE'
    })

if __name__ == '__main__':
    app.run(debug=True)