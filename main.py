import csv
from datetime import datetime

from db import SessionLocal
from models import WeatherRecord, WindDirection


CSV_PATH = "GlobalWeatherRepository.csv"

def to_int(v):
    if v is None or v == "":
        return None
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def to_float(v):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def to_date(v):
    if not v:
        return None
    try:
        return datetime.strptime(v, "%Y-%m-%d %H:%M").date()
    except ValueError:
        try:
            return datetime.fromisoformat(v).date()
        except ValueError:
            return None


def to_time(v):
    if not v:
        return None
    s = v.strip()
    if not s or s.lower().startswith("no "):
        return None
    for fmt in ("%I:%M %p", "%H:%M"):
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            continue
    return None


def to_dir(v):
    if not v:
        return None
    try:
        return WindDirection(v.strip().upper())
    except ValueError:
        return None


def row_to_record(row):
    country = (row.get("country") or "").strip()
    wind_dir = to_dir(row.get("wind_direction"))
    last_updated = to_date(row.get("last_updated"))
    wind_degree = to_int(row.get("wind_degree"))
    wind_kph = to_float(row.get("wind_kph"))

    if (not country or wind_dir is None or last_updated is None
            or wind_degree is None or wind_kph is None):
        return None

    return WeatherRecord(
        country=country,
        wind_degree=wind_degree,
        wind_kph=wind_kph,
        wind_direction=wind_dir,
        last_updated=last_updated,
        sunrise=to_time(row.get("sunrise")),
        air_quality_co=to_float(row.get("air_quality_Carbon_Monoxide")),
        air_quality_ozone=to_float(row.get("air_quality_Ozone")),
        air_quality_no2=to_float(row.get("air_quality_Nitrogen_dioxide")),
        air_quality_so2=to_float(row.get("air_quality_Sulphur_dioxide")),
        air_quality_pm2_5=to_float(row.get("air_quality_PM2.5")),
        air_quality_pm10=to_float(row.get("air_quality_PM10")),
        air_quality_us_epa_index=to_int(row.get("air_quality_us-epa-index")),
        air_quality_gb_defra_index=to_int(row.get("air_quality_gb-defra-index")),
    )


def load_csv(path=CSV_PATH):
    session = SessionLocal()
    total = 0
    try:
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                rec = row_to_record(row)
                if rec is None:
                    continue
                session.add(rec)
                total += 1
                if total % 1000 == 0:
                    session.commit()
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    return total


if __name__ == "__main__":
    n = load_csv()
    print(f"Завантажено записiв: {n}")
