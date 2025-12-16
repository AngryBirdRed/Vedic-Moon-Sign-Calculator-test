# Vedic Moon Sign Calculator

A high-precision Vedic astrology calculator that computes Moon Sign (Rashi) and Nakshatra using Swiss Ephemeris with Lahiri ayanamsa.

## Features

- **Accurate Calculations**: Uses Swiss Ephemeris for high-precision astronomical calculations
- **Lahiri Ayanamsa**: Implements the Lahiri ayanamsa system for sidereal zodiac calculations
- **Timezone Handling**: Proper timezone and DST conversion to UTC
- **Location Support**: Accepts coordinates or city names for birth location
- **RESTful API**: FastAPI-based endpoint for easy integration

## Installation

1. Install dependencies:

**On Windows:**
```powershell
py -m pip install -r requirements.txt
```

**On Linux/Mac:**
```bash
pip install -r requirements.txt
# or
python3 -m pip install -r requirements.txt
```

**Note**: 
- On Windows, use `py -m pip` instead of just `pip`
- If `timezonefinder` installation fails or takes too long (it's ~47MB), you can use `requirements-minimal.txt` instead. The calculator will work fine but will require the `timezone` parameter to be explicitly provided:
  ```powershell
  py -m pip install -r requirements-minimal.txt
  ```

2. Ensure Swiss Ephemeris files are available (pyswisseph includes them by default)

## Usage

### Running the API Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoint

**POST** `/calculate-moon-sign`

Request body:
```json
{
  "birth_date": "2000-01-15",
  "birth_time": "14:30:00",
  "birth_location": "28.6139,77.2090",
  "timezone": "Asia/Kolkata"
}
```

Response:
```json
{
  "moon_sign": "Dhanu",
  "moon_sign_number": 9,
  "nakshatra": "Purva Ashadha",
  "nakshatra_number": 20,
  "nakshatra_pada": 2,
  "moon_longitude": 253.456789,
  "calculation_datetime_utc": "2000-01-15T09:00:00+00:00"
}
```

### Parameters

- `birth_date` (required): Date in YYYY-MM-DD format
- `birth_time` (optional): Time in HH:MM:SS format (24-hour). Defaults to noon if not provided
- `birth_location` (required): Either coordinates as "lat,lon" or city name like "Kolkata, India"
- `timezone` (optional): IANA timezone name (e.g., "Asia/Kolkata"). If not provided, will attempt to infer from coordinates

## Calculation Logic

### Sidereal Zodiac with Lahiri Ayanamsa

The calculator uses Swiss Ephemeris with Lahiri ayanamsa (SIDM_LAHIRI) to convert tropical coordinates to sidereal coordinates. This is the standard ayanamsa used in Vedic astrology.

### Moon Sign (Rashi) Calculation

1. Convert birth date/time to UTC using proper timezone and DST handling
2. Calculate Julian Day Number for the birth moment
3. Use Swiss Ephemeris to calculate Moon's position in sidereal coordinates
4. Divide the sidereal longitude (0-360°) by 30° to determine the Rashi (1-12)

The 12 Rashis are:
1. Mesha (Aries) - 0-30°
2. Vrishabha (Taurus) - 30-60°
3. Mithuna (Gemini) - 60-90°
4. Karka (Cancer) - 90-120°
5. Simha (Leo) - 120-150°
6. Kanya (Virgo) - 150-180°
7. Tula (Libra) - 180-210°
8. Vrishchika (Scorpio) - 210-240°
9. Dhanu (Sagittarius) - 240-270°
10. Makara (Capricorn) - 270-300°
11. Kumbha (Aquarius) - 300-330°
12. Meena (Pisces) - 330-360°

### Nakshatra Calculation

1. Divide the sidereal longitude by 13.333...° (360°/27) to determine the Nakshatra (1-27)
2. Each Nakshatra is further divided into 4 Padas (quarters)
3. Calculate the Pada by dividing the position within the Nakshatra by 3.333...°

The 27 Nakshatras are evenly distributed across the zodiac, each spanning 13°20' (13.333...°).

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

### Test Coverage

The test suite includes comprehensive tests that verify:

1. **Modern Date Calculation**: Tests with dates after IST was established (2000+) to ensure accurate timezone handling
2. **Verified Calculations**: Tests that verify the calculation logic produces consistent and valid results
3. **Optional Parameters**: Tests that birth time defaults to noon when not provided
4. **Location Parsing**: Tests that both coordinate and city name formats work correctly
5. **Rashi Coverage**: Tests that verify all 12 Rashis can be calculated correctly

**Note**: The tests verify that:
- Moon sign (Rashi) numbers are valid (1-12) and match the calculated longitude ranges
- Nakshatra numbers are valid (1-27) and match the calculated longitude ranges
- Nakshatra Pada values are valid (1-4)
- All calculations use proper timezone conversion to UTC
- Swiss Ephemeris calculations produce valid results

## Architecture

```
app/
  ├── main.py              # FastAPI application and endpoints
  └── vedic_calculator.py  # Core calculation logic

tests/
  └── test_vedic_calculator.py  # Unit tests with reference charts
```

## Dependencies

- **FastAPI**: Modern web framework for the API
- **pyswisseph**: Python bindings for Swiss Ephemeris
- **pytz**: Timezone handling
- **geopy**: Geocoding for location parsing
- **timezonefinder**: Timezone inference from coordinates

## Notes

- The calculator uses Swiss Ephemeris's built-in ephemeris files
- All calculations are performed in UTC and then converted appropriately
- The implementation follows Vedic astrology conventions with Lahiri ayanamsa
- Timezone handling accounts for DST automatically through pytz

## License

This is a test implementation for evaluation purposes.

