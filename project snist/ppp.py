import requests
import os
from dotenv import load_dotenv
from typing import Dict, Optional
import sys

class WeatherAPIError(Exception):
    """Custom exception for weather API related errors"""
    pass
class WeatherApp:
    def __init__(self):
        load_dotenv()
        os.environ["WEATHER_API_KEY"] = "fc10c014fd2770b5ac230ada81c472f4"
        self.api_key = os.getenv("WEATHER_API_KEY")
        print("loaded api key:", self.api_key)
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
        
        if not self.api_key:
            raise WeatherAPIError("API key not found! Please set WEATHER_API_KEY in .env file")

    def validate_city(self, city: str) -> bool:
        """Validate city name input"""
        return bool(city and city.strip() and all(c.isalpha() or c.isspace() for c in city))

    def fetch_weather_data(self, city: str) -> Optional[Dict]:
        """Fetch weather data from API"""
        try:
            url = f"{self.base_url}?q={city}&appid={self.api_key}&units=metric"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.Timeout:
            raise WeatherAPIError("Request timed out. Check your internet connection.")
        except requests.RequestException as e:
            raise WeatherAPIError(f"Network error: {str(e)}")

    def parse_weather_data(self, data: Dict) -> Dict:
        """Parse and extract relevant weather information"""
        try:
            return {
                "city": data["name"],
                "country": data["sys"]["country"],
                "temperature": round(data["main"]["temp"], 1),
                "description": data["weather"][0]["description"].capitalize(),
                "humidity": data["main"]["humidity"],
                "wind_speed": round(data["wind"]["speed"], 1)
            }
        except KeyError as e:
            raise WeatherAPIError(f"Error parsing weather data: {str(e)}")

    def display_weather(self, weather_info: Dict) -> None:
        """Display weather information"""
        print("\n" + "="*40)
        print(f"🌍 Weather in {weather_info['city']}, {weather_info['country']}")
        print(f"🌡 Temperature: {weather_info['temperature']}°C")
        print(f"🌤 Condition: {weather_info['description']}")
        print(f"💧 Humidity: {weather_info['humidity']}%")
        print(f"💨 Wind Speed: {weather_info['wind_speed']} m/s")
        print("="*40 + "\n")

    def run(self):
        """Main application loop"""
        print("\n=== 🌦 Live Weather App ===")
        
        while True:
            city = input("\nEnter city name (or 'quit' to exit): ").strip()
            
            if city.lower() == 'quit':
                print("👋 Goodbye!")
                sys.exit(0)

            if not self.validate_city(city):
                print("❌ Invalid city name! Please use only letters and spaces.")
                continue

            try:
                data = self.fetch_weather_data(city)
                if data.get("cod") != 200:
                    print(f"❌ Error: {data.get('message', 'City not found!')}")
                    continue
                    
                weather_info = self.parse_weather_data(data)
                self.display_weather(weather_info)
                
            except WeatherAPIError as e:
                print(f"❌ {str(e)}")
            except Exception as e:
                print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    try:
        weather_app = WeatherApp()
        weather_app.run()
    except WeatherAPIError as e:
        print(f"❌ Setup error: {str(e)}")
    except KeyboardInterrupt:
        print("\n👋 Program terminated by user.")
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}")
