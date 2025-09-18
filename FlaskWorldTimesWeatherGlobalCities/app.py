import os
import requests
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Fetch API key from environment variables
API_KEY = os.getenv('OPENWEATHER_API_KEY')
BASE_WEATHER_URL = "http://api.openweathermap.org/data/2.5/weather"
BASE_AIR_URL = "http://api.openweathermap.org/data/2.5/air_pollution"

# Pre-defined list of major cities with their coordinates for accuracy
MAJOR_CITIES = {
    "New York": {"lat": 40.7128, "lon": -74.0060},
    "London": {"lat": 51.5074, "lon": -0.1278},
    "Tokyo": {"lat": 35.6895, "lon": 139.6917},
    "Sydney": {"lat": -33.8688, "lon": 151.2093},
    "Paris": {"lat": 48.8566, "lon": 2.3522},
    "Moscow": {"lat": 55.7558, "lon": 37.6173},
    "Dubai": {"lat": 25.276987, "lon": 55.296249},
    "Singapore": {"lat": 1.3521, "lon": 103.8198},
    "Vancouver": {"lat": 49.2827, "lon": -123.1207},
    "Cairo": {"lat": 30.0444, "lon": 31.2357},
    "Rio de Janeiro": {"lat": -22.9068, "lon": -43.1729},
}

def get_aqi_meaning(aqi_index):
    """Converts the AQI index to a human-readable string."""
    meanings = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
    return meanings.get(aqi_index, "Unknown")

@app.route('/')
def index():
    """Renders the main page with the list of cities."""
    return render_template('index.html', cities=MAJOR_CITIES.keys())

@app.route('/get_weather', methods=['POST'])
def get_weather():
    """API endpoint to fetch weather and air quality data for a selected city."""
    city_name = request.json.get('city')
    if not city_name or city_name not in MAJOR_CITIES:
        return jsonify({'error': 'Invalid city name provided.'}), 400

    if not API_KEY:
        return jsonify({'error': 'Server configuration error: API key is missing.'}), 500
        
    coords = MAJOR_CITIES[city_name]
    lat, lon = coords['lat'], coords['lon']

    try:
        # --- Fetch current weather data ---
        weather_params = {
            'lat': lat,
            'lon': lon,
            'appid': API_KEY,
            'units': 'metric'  # Use 'imperial' for Fahrenheit
        }
        weather_response = requests.get(BASE_WEATHER_URL, params=weather_params)
        weather_response.raise_for_status()  # Raise an exception for bad status codes
        weather_data = weather_response.json()

        # --- Fetch air pollution data ---
        air_params = {
            'lat': lat,
            'lon': lon,
            'appid': API_KEY
        }
        air_response = requests.get(BASE_AIR_URL, params=air_params)
        air_response.raise_for_status()
        air_data = air_response.json()

        # --- Process and combine data ---
        processed_data = {
            'city': weather_data['name'],
            'temperature': round(weather_data['main']['temp']),
            'description': weather_data['weather'][0]['description'].title(),
            'icon': weather_data['weather'][0]['icon'],
            'humidity': weather_data['main']['humidity'],
            'wind_speed': round(weather_data['wind']['speed'] * 3.6, 1), # m/s to km/h
            'timezone': weather_data['timezone'], # timezone offset in seconds from UTC
            'air_quality_index': air_data['list'][0]['main']['aqi'],
            'air_quality_meaning': get_aqi_meaning(air_data['list'][0]['main']['aqi'])
        }
        return jsonify(processed_data)

    except requests.exceptions.RequestException as e:
        print(f"API request error: {e}")
        return jsonify({'error': 'Failed to fetch data from weather service.'}), 503
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return jsonify({'error': 'An internal server error occurred.'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
