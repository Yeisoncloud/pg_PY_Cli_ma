import requests
import os
from datetime import datetime
import json

class WeatherAPI:
    def __init__(self, api_key=None):
        """
        Inicializa la clase WeatherAPI
        
        Args:
            api_key (str, optional): Clave de API de OpenWeatherMap
        """
       
        self.api_key = api_key or os.getenv('OPENWEATHER_API_KEY')
        if not self.api_key:
            self.api_key = "b9a784c22f3a42a572d480ce12e4d027"
        
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"

    def _make_request(self, params):
        """
        Hace una petición HTTP a la API
        
        Args:
            params (dict): Parámetros para la petición
            
        Returns:
            dict or None: Datos de la respuesta o None si hay error
        """
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get("cod") != 200:
                print(f"Error de la API: {data.get('message', 'Error desconocido')}")
                return None
                
            return data
            
        except requests.exceptions.Timeout:
            print("Error: Tiempo de espera agotado al conectar con la API")
            return None
        except requests.exceptions.ConnectionError:
            print("Error: No se pudo conectar con la API del clima")
            return None
        except requests.exceptions.HTTPError as e:
            print(f"Error HTTP: {e}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"Error en la petición: {e}")
            return None
        except json.JSONDecodeError:
            print("Error: Respuesta inválida de la API")
            return None

    def get_weather_by_city(self, city):
        """
        Obtiene datos del clima por nombre de ciudad
        
        Args:
            city (str): Nombre de la ciudad
            
        Returns:
            dict or None: Datos del clima formateados o None si hay error
        """
        if not city or not city.strip():
            print("Error: Debe proporcionar un nombre de ciudad válido")
            return None
            
        params = {
            'q': city.strip(),
            'appid': self.api_key,
            'units': 'metric',
            'lang': 'es'
        }
        
        data = self._make_request(params)
        return self.format_weather_data(data) if data else None

    def get_weather_by_coordinates(self, lat, lon):
        """
        Obtiene datos del clima por coordenadas
        
        Args:
            lat (float): Latitud
            lon (float): Longitud
            
        Returns:
            dict or None: Datos del clima formateados o None si hay error
        """
        try:
            lat = float(lat)
            lon = float(lon)
        except (ValueError, TypeError):
            print("Error: Las coordenadas deben ser números válidos")
            return None
            
        if not (-90 <= lat <= 90):
            print("Error: La latitud debe estar entre -90 y 90")
            return None
            
        if not (-180 <= lon <= 180):
            print("Error: La longitud debe estar entre -180 y 180")
            return None
        
        params = {
            'lat': lat,
            'lon': lon,
            'appid': self.api_key,
            'units': 'metric',
            'lang': 'es'
        }
        
        data = self._make_request(params)
        return self.format_weather_data(data) if data else None

    def _convert_timestamp(self, ts):
        """
        Convierte timestamp UNIX a fecha/hora legible
        
        Args:
            ts (int): Timestamp UNIX
            
        Returns:
            str: Hora en formato HH:MM o "N/A" si hay error
        """
        try:
            return datetime.fromtimestamp(ts).strftime('%H:%M')
        except (ValueError, TypeError, OSError):
            return "N/A"

    def format_weather_data(self, data):
        """
        Formatea los datos de la API de manera consistente
        
        Args:
            data (dict): Datos crudos de la API
            
        Returns:
            dict or None: Datos formateados o None si hay error
        """
        if not data or not isinstance(data, dict):
            return None
            
        try:
            required_fields = ['main', 'weather', 'wind', 'sys']
            for field in required_fields:
                if field not in data:
                    print(f"Error: Campo requerido '{field}' no encontrado en la respuesta")
                    return None
            
            formatted = {
                "name": data.get("name", "Ciudad desconocida"),
                "country": data.get("sys", {}).get("country", "N/A"),
                "temperature": round(data["main"]["temp"], 1),
                "feels_like": round(data["main"]["feels_like"], 1),
                "description": data["weather"][0]["description"].title(),
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "wind_speed": data["wind"].get("speed", 0),
                "wind_direction": data["wind"].get("deg", "N/A"),
                "visibility": data.get("visibility", "N/A"),
                "cloudiness": data.get("clouds", {}).get("all", "N/A"),
                "sunrise": self._convert_timestamp(data["sys"].get("sunrise", 0)),
                "sunset": self._convert_timestamp(data["sys"].get("sunset", 0)),
                "last_update": self._convert_timestamp(data.get("dt", 0)),
                "coordinates": {
                    "lat": data.get("coord", {}).get("lat", "N/A"),
                    "lon": data.get("coord", {}).get("lon", "N/A")
                }
            }
            return formatted
            
        except (KeyError, IndexError, TypeError) as e:
            print(f"Error al formatear datos del clima: {e}")
            return None

    def display_weather(self, weather_data):
        """
        Muestra los datos del clima de forma legible
        
        Args:
            weather_data (dict): Datos del clima formateados
        """
        if not weather_data:
            print("No hay datos del clima para mostrar")
            return
            
        print(f"\n  Clima en {weather_data['name']}, {weather_data['country']}")
        print("=" * 50)
        print(f"Temperatura: {weather_data['temperature']}°C (Se siente como {weather_data['feels_like']}°C)")
        print(f"Descripción: {weather_data['description']}")
        print(f"Humedad: {weather_data['humidity']}%")
        print(f"Presión: {weather_data['pressure']} hPa")
        print(f"Viento: {weather_data['wind_speed']} m/s")
        
        if weather_data['visibility'] != "N/A":
            print(f"👁️  Visibilidad: {weather_data['visibility']} metros")
            
        if weather_data['cloudiness'] != "N/A":
            print(f"☁️  Nubosidad: {weather_data['cloudiness']}%")
            
        print(f"Amanecer: {weather_data['sunrise']}")
        print(f"Atardecer: {weather_data['sunset']}")
        print(f"Coordenadas: {weather_data['coordinates']['lat']}, {weather_data['coordinates']['lon']}")
        print(f"Última actualización: {weather_data['last_update']}")


def main():
    """Función principal para probar la API"""

    weather = WeatherAPI()
    
    print("Bienvenido al Cliente del Clima")
    print("=" * 40)
    
    while True:
        print("\nOpciones:")
        print("1. Buscar por ciudad")
        print("2. Buscar por coordenadas")
        print("3. Salir")
        
        choice = input("\nSeleccione una opción (1-3): ").strip()
        
        if choice == "1":
            city = input("Ingrese el nombre de la ciudad: ").strip()
            if city:
                print(f"\nBuscando clima para {city}...")
                weather_data = weather.get_weather_by_city(city)
                weather.display_weather(weather_data)
            else:
                print("Error: Debe ingresar un nombre de ciudad")
                
        elif choice == "2":
            try:
                lat = input("Ingrese la latitud: ").strip()
                lon = input("Ingrese la longitud: ").strip()
                
                if lat and lon:
                    print(f"\nBuscando clima para coordenadas {lat}, {lon}...")
                    weather_data = weather.get_weather_by_coordinates(lat, lon)
                    weather.display_weather(weather_data)
                else:
                    print("Error: Debe ingresar ambas coordenadas")
                    
            except KeyboardInterrupt:
                print("\nOperación cancelada")
                
        elif choice == "3":
            print("¡Gracias por usar el Cliente del Clima! 👋")
            break
            
        else:
            print("Opción no válida. Por favor seleccione 1, 2 o 3.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n¡Adiós!")
    except Exception as e:
        print(f"\nError inesperado: {e}")