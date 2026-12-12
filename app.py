import math
from pathlib import Path

from flask import Flask, render_template, request
import joblib
import pandas as pd

app = Flask(__name__)

MODEL_PATH = Path(__file__).resolve().with_name('landslide_model.pkl')
model = joblib.load(MODEL_PATH)

sensor_values = {
    'soil': 0,
    'tilt': 0,
    'risk': 'SAFE'
}

@app.route('/')
def home():
    return render_template('index.html', data=sensor_values)

@app.route('/update')
def update():
    try:
        soil = float(request.args['soil'])
        tilt = float(request.args['tilt'])
    except (KeyError, TypeError, ValueError):
        return "soil and tilt must be provided as numbers", 400

    if not math.isfinite(soil) or not math.isfinite(tilt):
        return "soil and tilt must be finite numbers", 400

    prediction = model.predict(pd.DataFrame([{
        'soil': soil,
        'tilt': tilt,
    }]))

    sensor_values['soil'] = soil
    sensor_values['tilt'] = tilt
    sensor_values['risk'] = prediction[0]

    return "Data Updated"

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=False)