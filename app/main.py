"""
FastAPI endpoint for Vedic Moon Sign and Nakshatra calculation.
"""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from app.vedic_calculator import VedicCalculator, CalculationResult

app = FastAPI(
    title="Vedic Moon Sign Calculator",
    description="Calculate Vedic Moon Sign (Rashi) and Nakshatra using Swiss Ephemeris",
    version="1.0.0"
)

# Serve static files
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class BirthData(BaseModel):
    """Request model for birth data."""
    birth_date: str = Field(..., description="Birth date in YYYY-MM-DD format")
    birth_time: Optional[str] = Field(None, description="Birth time in HH:MM:SS format (24-hour). If not provided, defaults to noon")
    birth_location: str = Field(..., description="Birth location as 'City, Country' or coordinates 'lat,lon'")
    timezone: Optional[str] = Field(None, description="Timezone (e.g., 'America/New_York'). If not provided, will attempt to infer from location")


class MoonSignResponse(BaseModel):
    """Response model for Moon Sign calculation."""
    moon_sign: str = Field(..., description="Moon sign (Rashi) in Sanskrit/English")
    moon_sign_number: int = Field(..., description="Moon sign number (1-12)")
    nakshatra: str = Field(..., description="Nakshatra name")
    nakshatra_number: int = Field(..., description="Nakshatra number (1-27)")
    nakshatra_pada: int = Field(..., description="Nakshatra pada (1-4)")
    moon_longitude: float = Field(..., description="Moon longitude in degrees (sidereal)")
    calculation_datetime_utc: str = Field(..., description="Calculated datetime in UTC")


@app.get("/")
async def root():
    """Serve the frontend."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "service": "Vedic Moon Sign Calculator"}


@app.post("/calculate-moon-sign", response_model=MoonSignResponse)
async def calculate_moon_sign(birth_data: BirthData):
    """
    Calculate Vedic Moon Sign (Rashi) and Nakshatra.
    
    Accepts birth date, optional birth time, and birth location.
    Uses Swiss Ephemeris with Lahiri ayanamsa for accurate calculations.
    """
    try:
        calculator = VedicCalculator()
        result = calculator.calculate_moon_sign(
            birth_date=birth_data.birth_date,
            birth_time=birth_data.birth_time,
            birth_location=birth_data.birth_location,
            timezone=birth_data.timezone
        )
        
        return MoonSignResponse(
            moon_sign=result.moon_sign,
            moon_sign_number=result.moon_sign_number,
            nakshatra=result.nakshatra,
            nakshatra_number=result.nakshatra_number,
            nakshatra_pada=result.nakshatra_pada,
            moon_longitude=result.moon_longitude,
            calculation_datetime_utc=result.calculation_datetime_utc
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

