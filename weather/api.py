"""
Real-time weather data integration
Fetches live weather conditions from OpenWeatherMap API
"""
import requests
import time
from typing import Optional, Dict
import config


class WeatherAPI:
    """
    Fetches real-time weather data for terrain location
    """
    
    def __init__(self, api_key: Optional[str] = None, cache_minutes: int = 10):
        """
        Initialize weather API client
        
        Args:
            api_key: OpenWeatherMap API key (get free at https://openweathermap.org/api)
            cache_minutes: How long to cache weather data
        """
        self.api_key = api_key or config.WEATHER_API_KEY
        self.cache_minutes = cache_minutes
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
        
        # Cache
        self._last_fetch = 0
        self._cached_data = None
        
        if not self.api_key or self.api_key == "YOUR_API_KEY_HERE":
            print("\n⚠ Weather API key not set!")
            print("  Get a free key at: https://openweathermap.org/api")
            print("  Add to config.py: WEATHER_API_KEY = 'your_key_here'")
            self.enabled = False
        else:
            self.enabled = True
            print(f"\n✓ Weather API initialized (cache: {cache_minutes}min)")
    
    def get_weather(self, lat: float, lon: float, force_refresh: bool = False) -> Optional[Dict]:
        """
        Fetch current weather for location
        
        Args:
            lat: Latitude
            lon: Longitude
            force_refresh: Skip cache and fetch fresh data
        
        Returns:
            Weather data dict or None if unavailable
        """
        if not self.enabled:
            return self._get_mock_weather()
        
        # Check cache
        now = time.time()
        if not force_refresh and self._cached_data and (now - self._last_fetch) < (self.cache_minutes * 60):
            return self._cached_data
        
        # Fetch fresh data
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'  # Celsius
            }
            
            response = requests.get(self.base_url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse into simplified format
            weather = self._parse_weather(data)
            
            # Update cache
            self._cached_data = weather
            self._last_fetch = now
            
            print(f"\n✓ Weather updated: {weather['description']}")
            print(f"  Temp: {weather['temperature']:.1f}°C")
            print(f"  Clouds: {weather['cloud_coverage']}%")
            print(f"  Wind: {weather['wind_speed']:.1f} m/s")
            
            return weather
            
        except requests.exceptions.RequestException as e:
            print(f"⚠ Weather fetch failed: {e}")
            return self._get_mock_weather()
        except Exception as e:
            print(f"⚠ Weather parse error: {e}")
            return self._get_mock_weather()
    
    def _parse_weather(self, data: Dict) -> Dict:
        """Parse OpenWeatherMap response into simplified format"""
        return {
            'temperature': data['main']['temp'],
            'feels_like': data['main']['feels_like'],
            'humidity': data['main']['humidity'],
            'pressure': data['main']['pressure'],
            'cloud_coverage': data['clouds']['all'],
            'wind_speed': data['wind']['speed'],
            'wind_direction': data['wind'].get('deg', 0),
            'weather_id': data['weather'][0]['id'],
            'description': data['weather'][0]['description'],
            'icon': data['weather'][0]['icon'],
            'visibility': data.get('visibility', 10000),
            'rain_1h': data.get('rain', {}).get('1h', 0.0),
            'snow_1h': data.get('snow', {}).get('1h', 0.0),
            'timestamp': data['dt'],
            # Real sunrise/sunset times from location
            'sunrise': data['sys']['sunrise'],
            'sunset': data['sys']['sunset'],
            'timezone_offset': data['timezone']  # Seconds from UTC
        }
    
    def _get_mock_weather(self) -> Dict:
        """Return mock weather data when API is unavailable"""
        import time
        now = int(time.time())
        return {
            'temperature': 8.0,
            'feels_like': 6.0,
            'humidity': 75,
            'pressure': 1013,
            'cloud_coverage': 60,
            'wind_speed': 5.5,
            'wind_direction': 270,
            'weather_id': 803,
            'description': 'broken clouds (mock data)',
            'icon': '04d',
            'visibility': 8000,
            'rain_1h': 0.0,
            'snow_1h': 0.0,
            'timestamp': now,
            'sunrise': now - 3600 * 6,  # Mock: 6 hours ago
            'sunset': now + 3600 * 6,   # Mock: 6 hours from now
            'timezone_offset': 0
        }
    
    def get_fog_density(self, weather: Dict) -> float:
        """
        Calculate fog density based on weather conditions
        
        Returns:
            Fog density (0.0 = clear, 1.0 = very foggy)
        """
        # Factors: humidity, visibility, cloud coverage
        humidity_factor = weather['humidity'] / 100.0
        visibility_factor = max(0.0, 1.0 - weather['visibility'] / 10000.0)
        cloud_factor = weather['cloud_coverage'] / 100.0
        
        # Iceland often has mist/fog even in good weather
        base_fog = 0.1
        
        fog = base_fog + (humidity_factor * 0.3 + visibility_factor * 0.4 + cloud_factor * 0.2)
        return min(1.0, fog)
    
    def get_precipitation_type(self, weather: Dict) -> str:
        """
        Determine precipitation type
        
        Returns:
            'none', 'rain', 'snow', or 'mixed'
        """
        if weather['snow_1h'] > 0:
            if weather['rain_1h'] > 0:
                return 'mixed'
            return 'snow'
        elif weather['rain_1h'] > 0:
            return 'rain'
        
        # Check weather ID
        weather_id = weather['weather_id']
        if 600 <= weather_id < 700:  # Snow
            return 'snow'
        elif 500 <= weather_id < 600:  # Rain
            return 'rain'
        elif 300 <= weather_id < 400:  # Drizzle
            return 'rain'
        
        return 'none'
    
    def get_sky_color(self, weather: Dict, time_of_day: float = 0.5) -> tuple:
        """
        Calculate sky color based on weather and time
        
        Args:
            weather: Weather data dict
            time_of_day: 0.0 = midnight, 0.5 = noon, 1.0 = midnight
        
        Returns:
            RGB tuple (0-1 range)
        """
        # Base sky color (time of day)
        if time_of_day < 0.25:  # Night
            base = (0.05, 0.05, 0.15)
        elif time_of_day < 0.35:  # Dawn
            base = (0.6, 0.4, 0.5)
        elif time_of_day < 0.65:  # Day
            base = (0.5, 0.7, 0.9)
        elif time_of_day < 0.75:  # Dusk
            base = (0.7, 0.5, 0.4)
        else:  # Night
            base = (0.05, 0.05, 0.15)
        
        # Modify by cloud coverage (darker when cloudy)
        cloud_factor = 1.0 - (weather['cloud_coverage'] / 200.0)
        
        return (
            base[0] * cloud_factor,
            base[1] * cloud_factor,
            base[2] * cloud_factor
        )
    
    def get_real_time_of_day(self, weather: Dict) -> float:
        """
        Calculate actual time of day (0.0-1.0) based on location's real time
        Uses sunrise/sunset data from weather API
        
        Args:
            weather: Weather data with timestamp, sunrise, sunset
        
        Returns:
            Time of day: 0.0 = midnight, 0.5 = noon, 1.0 = midnight
        """
        import time
        
        current_time = weather['timestamp']
        sunrise = weather['sunrise']
        sunset = weather['sunset']
        
        # Calculate day length
        day_length = sunset - sunrise
        
        # Calculate seconds into the day (from midnight local time)
        # Account for timezone offset
        timezone_offset = weather.get('timezone_offset', 0)
        local_time = current_time + timezone_offset
        seconds_since_midnight = local_time % 86400  # 86400 = seconds in a day
        
        # Convert to 0.0-1.0 range
        time_of_day = seconds_since_midnight / 86400.0
        
        return time_of_day
    
    def is_daytime(self, weather: Dict) -> bool:
        """
        Check if it's currently daytime at the location
        
        Args:
            weather: Weather data with sunrise/sunset
        
        Returns:
            True if sun is up, False if night
        """
        current_time = weather['timestamp']
        sunrise = weather['sunrise']
        sunset = weather['sunset']
        
        return sunrise <= current_time <= sunset
