"""
Example usage of the Vedic Moon Sign Calculator.
"""
from app.vedic_calculator import VedicCalculator

def main():
    calculator = VedicCalculator()
    
    # Example 1: With full birth details
    print("Example 1: Full birth details")
    print("=" * 50)
    result = calculator.calculate_moon_sign(
        birth_date="2000-01-15",
        birth_time="14:30:00",
        birth_location="28.6139,77.2090",  # New Delhi
        timezone="Asia/Kolkata"
    )
    print(f"Birth: 2000-01-15 14:30:00 IST, New Delhi")
    print(f"Moon Sign: {result.moon_sign} (Rashi #{result.moon_sign_number})")
    print(f"Nakshatra: {result.nakshatra} (#{result.nakshatra_number}), Pada: {result.nakshatra_pada}")
    print(f"Moon Longitude: {result.moon_longitude:.6f}°")
    print(f"UTC Time: {result.calculation_datetime_utc}")
    print()
    
    # Example 2: Without birth time (defaults to noon)
    print("Example 2: Without birth time (defaults to noon)")
    print("=" * 50)
    result = calculator.calculate_moon_sign(
        birth_date="1990-06-20",
        birth_location="40.7128,-74.0060",  # New York
        timezone="America/New_York"
    )
    print(f"Birth: 1990-06-20 (noon), New York")
    print(f"Moon Sign: {result.moon_sign} (Rashi #{result.moon_sign_number})")
    print(f"Nakshatra: {result.nakshatra} (#{result.nakshatra_number}), Pada: {result.nakshatra_pada}")
    print(f"Moon Longitude: {result.moon_longitude:.6f}°")
    print()

if __name__ == "__main__":
    main()

