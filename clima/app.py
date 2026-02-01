from flask import Flask, request, jsonify, render_template
import requests
import os
from datetime import datetime

app = Flask(__name__)


OPENWEATHER_API_KEY = "b9a784c22f3a42a572d480ce12e4d027"  # Tu API key de OpenWeatherMap
WEATHER_API_URL = "http://api.openweathermap.org/data/2.5/weather"

class WeatherAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = WEATHER_API_URL
    
    def get_weather_by_city(self, city_name):
        """Obtiene datos del clima por nombre de ciudad"""
        try:
            params = {
                'q': city_name,
                'appid': self.api_key,
                'units': 'metric',
                'lang': 'es'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 401:
                return {"error": "API key inválida. Configure su clave de OpenWeatherMap."}
            elif response.status_code == 404:
                return {"error": f"Ciudad '{city_name}' no encontrada. Verifique el nombre."}
            elif response.status_code != 200:
                return {"error": f"Error del servicio meteorológico (Código: {response.status_code})"}
            
            return response.json()
            
        except requests.exceptions.Timeout:
            return {"error": "Tiempo de espera agotado. Intente nuevamente."}
        except requests.exceptions.ConnectionError:
            return {"error": "No se pudo conectar al servicio meteorológico."}
        except Exception as e:
            return {"error": f"Error inesperado: {str(e)}"}

    def get_weather_by_coordinates(self, lat, lon):
        """Obtiene datos del clima por coordenadas"""
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric',
                'lang': 'es'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 401:
                return {"error": "API key inválida. Configure su clave de OpenWeatherMap."}
            elif response.status_code == 400:
                return {"error": "Coordenadas inválidas. Verifique los valores de latitud y longitud."}
            elif response.status_code != 200:
                return {"error": f"Error del servicio meteorológico (Código: {response.status_code})"}
            
            return response.json()
            
        except requests.exceptions.Timeout:
            return {"error": "Tiempo de espera agotado. Intente nuevamente."}
        except requests.exceptions.ConnectionError:
            return {"error": "No se pudo conectar al servicio meteorológico."}
        except Exception as e:
            return {"error": f"Error inesperado: {str(e)}"}

    def format_weather_data(self, data):
        """Formatea los datos del clima para la respuesta"""
        if isinstance(data, dict) and "error" in data:
            return data
            
        try:
            weather_info = {
                'name': data.get('name', 'Ciudad'),
                'temperature': round(data['main']['temp']),
                'feels_like': f"{round(data['main']['feels_like'])} °C",
                'description': data['weather'][0]['description'].capitalize(),
                'humidity': f"{data['main']['humidity']}%",
                'pressure': f"{data['main']['pressure']} hPa",
                'wind_speed': round(data['wind'].get('speed', 0), 1),
                'icon': data['weather'][0]['icon']
            }
            
            # Formatear sunrise y sunset si están disponibles
            if 'sys' in data:
                if 'sunrise' in data['sys']:
                    sunrise = datetime.fromtimestamp(data['sys']['sunrise'])
                    weather_info['sunrise'] = sunrise.strftime('%H:%M')
                if 'sunset' in data['sys']:
                    sunset = datetime.fromtimestamp(data['sys']['sunset'])
                    weather_info['sunset'] = sunset.strftime('%H:%M')
            
            return weather_info
            
        except KeyError as e:
            return {"error": f"Datos incompletos del servicio meteorológico: {str(e)}"}


weather_api = WeatherAPI(OPENWEATHER_API_KEY)

@app.route('/')
def index():
    """Sirve la página principal unificada"""
    return render_template('index.html')

@app.route('/api/weather/city', methods=['POST'])
def get_weather_by_city():
    """API endpoint para buscar clima por ciudad"""
    try:
        data = request.get_json()
        
        if not data or 'city' not in data:
            return jsonify({"error": "No se proporcionó un nombre de ciudad"}), 400
        
        city = data['city'].strip()
        if not city:
            return jsonify({"error": "El nombre de la ciudad no puede estar vacío"}), 400
        
        # Obtener datos del clima
        weather_data = weather_api.get_weather_by_city(city)
        
        if isinstance(weather_data, dict) and "error" in weather_data:
            return jsonify(weather_data), 404
        
        # Formatear los datos para la respuesta
        formatted_data = weather_api.format_weather_data(weather_data)
        
        if isinstance(formatted_data, dict) and "error" in formatted_data:
            return jsonify(formatted_data), 500
        
        return jsonify(formatted_data)
        
    except Exception as e:
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500

@app.route('/api/weather/coordinates', methods=['POST'])
def get_weather_by_coordinates():
    """API endpoint para buscar clima por coordenadas"""
    try:
        data = request.get_json()
        
        if not data or 'lat' not in data or 'lon' not in data:
            return jsonify({"error": "Se requieren latitud y longitud"}), 400
        
        try:
            lat = float(data['lat'])
            lon = float(data['lon'])
        except (ValueError, TypeError):
            return jsonify({"error": "Latitud y longitud deben ser valores numéricos válidos"}), 400
        
        # Validar rango de coordenadas
        if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            return jsonify({"error": "Coordenadas fuera de rango válido"}), 400
        
        # Obtener datos del clima
        weather_data = weather_api.get_weather_by_coordinates(lat, lon)
        
        if isinstance(weather_data, dict) and "error" in weather_data:
            return jsonify(weather_data), 404
        
        # Formatear los datos para la respuesta
        formatted_data = weather_api.format_weather_data(weather_data)
        
        if isinstance(formatted_data, dict) and "error" in formatted_data:
            return jsonify(formatted_data), 500
        
        return jsonify(formatted_data)
        
    except Exception as e:
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint no encontrado"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Error interno del servidor"}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'    
    app.run(host='0.0.0.0', port=port, debug=debug_mode)