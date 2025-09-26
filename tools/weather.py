import requests

class Weather:
    @staticmethod
    def get_weather(city: str = None, latitude: float = None, longitude: float = None) -> str:
        try:
            if city:
                url = f"https://wttr.in/{city}?format=j1"
            elif latitude and longitude:
                url = f"https://wttr.in/{latitude},{longitude}?format=j1"
            else:
                url = "https://wttr.in/?format=j1"

            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return f"Error: Could not fetch weather data (status {response.status_code})"

            data = response.json()
            current = data['current_condition'][0]

            location = data['nearest_area'][0]
            location_name = location.get('areaName', [{}])[0].get('value', 'Unknown')
            country = location.get('country', [{}])[0].get('value', '')

            weather_info = f"Weather for {location_name}, {country}:\n"
            weather_info += f"Temperature: {current['temp_C']}°C ({current['temp_F']}°F)\n"
            weather_info += f"Feels like: {current['FeelsLikeC']}°C ({current['FeelsLikeF']}°F)\n"
            weather_info += f"Condition: {current['weatherDesc'][0]['value']}\n"
            weather_info += f"Humidity: {current['humidity']}%\n"
            weather_info += f"Wind: {current['windspeedKmph']} km/h {current['winddir16Point']}\n"
            weather_info += f"Pressure: {current['pressure']} mb\n"

            return weather_info
        except Exception as e:
            return f"Error fetching weather: {str(e)}"