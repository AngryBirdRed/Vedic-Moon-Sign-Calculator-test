"""
Vedic astrology calculator using Swiss Ephemeris.
Calculates Moon Sign (Rashi) and Nakshatra with Lahiri ayanamsa.
"""
import swisseph as swe
from datetime import datetime
from typing import Optional, Tuple
from dataclasses import dataclass
import pytz
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
try:
    from timezonefinder import TimezoneFinder
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

# Initialize Swiss Ephemeris
swe.set_ephe_path('')  # Use built-in ephemeris files


@dataclass
class CalculationResult:
    """Result of Vedic calculation."""
    moon_sign: str
    moon_sign_number: int
    nakshatra: str
    nakshatra_number: int
    nakshatra_pada: int
    moon_longitude: float
    calculation_datetime_utc: str


class VedicCalculator:
    """Vedic astrology calculator with Swiss Ephemeris."""
    
    # Moon sign (Rashi) names
    RASHI_NAMES = [
        "Mesha", "Vrishabha", "Mithuna", "Karka", 
        "Simha", "Kanya", "Tula", "Vrishchika",
        "Dhanu", "Makara", "Kumbha", "Meena"
    ]
    
    # Nakshatra names
    NAKSHATRA_NAMES = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
        "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
        "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
        "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
    ]
    
    # Lahiri ayanamsa constant (approximate, for precise calculation use swe.get_ayanamsa)
    LAHIRI_AYANAMSA = 1  # swe.SIDM_LAHIRI
    
    def __init__(self):
        """Initialize calculator."""
        # Set Lahiri ayanamsa
        swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    
    def _parse_location(self, location: str) -> Tuple[float, float]:
        """
        Parse location string to latitude and longitude.
        Accepts either 'City, Country' or 'lat,lon' format.
        """
        location = location.strip()
        
        # Try parsing as coordinates first
        if ',' in location:
            parts = [p.strip() for p in location.split(',')]
            if len(parts) == 2:
                try:
                    lat = float(parts[0])
                    lon = float(parts[1])
                    if -90 <= lat <= 90 and -180 <= lon <= 180:
                        return lat, lon
                except ValueError:
                    pass
        
        # Try geocoding
        try:
            geolocator = Nominatim(user_agent="vedic_calculator")
            location_obj = geolocator.geocode(location, timeout=10)
            if location_obj:
                return location_obj.latitude, location_obj.longitude
        except (GeocoderTimedOut, GeocoderServiceError, Exception):
            pass
        
        raise ValueError(f"Could not parse location: {location}. Please provide coordinates as 'lat,lon' or a valid location name.")
    
    def _get_timezone(self, lat: float, lon: float, timezone: Optional[str] = None) -> pytz.BaseTzInfo:
        """
        Get timezone for location.
        If timezone is provided, use it. Otherwise, try to infer from coordinates.
        """
        if timezone:
            try:
                return pytz.timezone(timezone)
            except pytz.exceptions.UnknownTimeZoneError:
                raise ValueError(f"Unknown timezone: {timezone}")
        
        # Try to infer timezone from coordinates using timezonefinder
        if TF_AVAILABLE:
            try:
                tf = TimezoneFinder()
                tz_name = tf.timezone_at(lat=lat, lng=lon)
                if tz_name:
                    return pytz.timezone(tz_name)
            except Exception:
                pass
        
        raise ValueError("Timezone is required. Please provide timezone parameter (e.g., 'America/New_York', 'Asia/Kolkata').")
    
    def _parse_datetime(self, date_str: str, time_str: Optional[str], tz: pytz.BaseTzInfo) -> datetime:
        """
        Parse birth date and time, convert to UTC.
        """
        # Parse date
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Invalid date format: {date_str}. Expected YYYY-MM-DD")
        
        # Parse time (default to noon if not provided)
        if time_str:
            try:
                time_obj = datetime.strptime(time_str, "%H:%M:%S").time()
            except ValueError:
                try:
                    time_obj = datetime.strptime(time_str, "%H:%M").time()
                except ValueError:
                    raise ValueError(f"Invalid time format: {time_str}. Expected HH:MM:SS or HH:MM")
        else:
            time_obj = datetime.strptime("12:00:00", "%H:%M:%S").time()
        
        # Combine date and time
        dt = datetime.combine(date_obj.date(), time_obj)
        
        # Localize to timezone and convert to UTC
        dt_local = tz.localize(dt)
        dt_utc = dt_local.astimezone(pytz.UTC)
        
        return dt_utc
    
    def _calculate_moon_position(self, dt_utc: datetime, lat: float, lon: float) -> float:
        """
        Calculate Moon's sidereal longitude using Swiss Ephemeris.
        Returns longitude in degrees (0-360).
        """
        # Convert datetime to Julian Day Number
        year = dt_utc.year
        month = dt_utc.month
        day = dt_utc.day
        hour = dt_utc.hour
        minute = dt_utc.minute
        second = dt_utc.second
        
        # Calculate Julian Day Number
        jd = swe.julday(year, month, day, hour + minute/60.0 + second/3600.0, swe.GREG_CAL)
        
        # Calculate Moon position (body = 1 for Moon)
        # Use sidereal mode (already set to Lahiri)
        xx, ret = swe.calc_ut(jd, swe.MOON, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
        
        if ret < 0:
            raise ValueError(f"Swiss Ephemeris calculation error: {ret}")
        
        # xx[0] is longitude in degrees
        moon_longitude = xx[0]
        
        # Normalize to 0-360
        moon_longitude = moon_longitude % 360
        if moon_longitude < 0:
            moon_longitude += 360
        
        return moon_longitude
    
    def _longitude_to_rashi(self, longitude: float) -> Tuple[int, str]:
        """
        Convert sidereal longitude to Rashi (Moon sign).
        Returns (rashi_number, rashi_name) where rashi_number is 1-12.
        """
        # Normalize longitude to 0-360 (handle edge case where it might be exactly 360)
        longitude = longitude % 360
        if longitude == 360.0:
            longitude = 0.0
        
        # Each sign is 30 degrees (0-30 = Mesha, 30-60 = Vrishabha, etc.)
        rashi_number = int(longitude / 30) + 1
        if rashi_number > 12:
            rashi_number = 1  # Wrap around to first sign
        
        rashi_name = self.RASHI_NAMES[rashi_number - 1]
        return rashi_number, rashi_name
    
    def _longitude_to_nakshatra(self, longitude: float) -> Tuple[int, str, int]:
        """
        Convert sidereal longitude to Nakshatra and Pada.
        Returns (nakshatra_number, nakshatra_name, pada) where:
        - nakshatra_number is 1-27
        - pada is 1-4
        """
        # Normalize longitude to 0-360
        longitude = longitude % 360
        if longitude == 360.0:
            longitude = 0.0
        
        # Each nakshatra is 13.333... degrees (360/27 = 13.333...)
        nakshatra_span = 360.0 / 27.0
        
        nakshatra_number = int(longitude / nakshatra_span) + 1
        if nakshatra_number > 27:
            nakshatra_number = 1  # Wrap around to first nakshatra
        
        # Calculate pada (each nakshatra has 4 padas, each pada is 3.333... degrees)
        pada_span = nakshatra_span / 4.0
        position_in_nakshatra = longitude % nakshatra_span
        pada = int(position_in_nakshatra / pada_span) + 1
        if pada > 4:
            pada = 1  # Wrap around to first pada
        
        nakshatra_name = self.NAKSHATRA_NAMES[nakshatra_number - 1]
        return nakshatra_number, nakshatra_name, pada
    
    def calculate_moon_sign(
        self,
        birth_date: str,
        birth_location: str,
        birth_time: Optional[str] = None,
        timezone: Optional[str] = None
    ) -> CalculationResult:
        """
        Calculate Vedic Moon Sign and Nakshatra.
        
        Args:
            birth_date: Date in YYYY-MM-DD format
            birth_location: Location as 'City, Country' or 'lat,lon'
            birth_time: Optional time in HH:MM:SS format (defaults to noon)
            timezone: Optional timezone (e.g., 'Asia/Kolkata'). Required if location doesn't provide it.
        
        Returns:
            CalculationResult with Moon sign and Nakshatra details
        """
        # Parse location
        lat, lon = self._parse_location(birth_location)
        
        # Get timezone
        tz = self._get_timezone(lat, lon, timezone)
        
        # Parse datetime and convert to UTC
        dt_utc = self._parse_datetime(birth_date, birth_time, tz)
        
        # Calculate Moon position
        moon_longitude = self._calculate_moon_position(dt_utc, lat, lon)
        
        # Calculate Rashi
        rashi_number, rashi_name = self._longitude_to_rashi(moon_longitude)
        
        # Calculate Nakshatra
        nakshatra_number, nakshatra_name, pada = self._longitude_to_nakshatra(moon_longitude)
        
        return CalculationResult(
            moon_sign=rashi_name,
            moon_sign_number=rashi_number,
            nakshatra=nakshatra_name,
            nakshatra_number=nakshatra_number,
            nakshatra_pada=pada,
            moon_longitude=round(moon_longitude, 6),
            calculation_datetime_utc=dt_utc.isoformat()
        )

