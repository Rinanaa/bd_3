import csv
from datetime import datetime

from db import SessionLocal
from models import WeatherRecord, AirQuality, WindDirection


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


def compute_should_go_outside(wind_kph, us_epa_index, pm2_5, pm10):
    """
    Чи варто йти на вулицю.
    Повертає False якщо ХОЧА Б ОДИН критерій порушено:
      - вiтер >= 36 km/h (10 m/s)
      - EPA index > 2 (3..6 = Unhealthy)
      - PM2.5 >= 35
      - PM10 >= 150
    Якщо якiсь данi None — критерiй пропускається.
    Дефолт: True.
    """
    if wind_kph is not None and wind_kph >= 36:
        return False
    if us_epa_index is not None and us_epa_index > 2:
        return False
    if pm2_5 is not None and pm2_5 >= 35:
        return False
    if pm10 is not None and pm10 >= 150:
        return False
    return True


def row_to_record(row):
    country = (row.get("country") or "").strip()
    wind_dir = to_dir(row.get("wind_direction"))
    last_updated = to_date(row.get("last_updated"))
    wind_degree = to_int(row.get("wind_degree"))
    wind_kph = to_float(row.get("wind_kph"))

    if (not country or wind_dir is None or last_updated is None
            or wind_degree is None or wind_kph is None):
        return None

    us_epa = to_int(row.get("air_quality_us-epa-index"))
    pm25 = to_float(row.get("air_quality_PM2.5"))
    pm10 = to_float(row.get("air_quality_PM10"))

    weather = WeatherRecord(
        country=country,
        wind_degree=wind_degree,
        wind_kph=wind_kph,
        wind_direction=wind_dir,
        last_updated=last_updated,
        sunrise=to_time(row.get("sunrise")),
    )
    weather.air_quality = AirQuality(
        co=to_float(row.get("air_quality_Carbon_Monoxide")),
        ozone=to_float(row.get("air_quality_Ozone")),
        no2=to_float(row.get("air_quality_Nitrogen_dioxide")),
        so2=to_float(row.get("air_quality_Sulphur_dioxide")),
        pm2_5=pm25,
        pm10=pm10,
        us_epa_index=us_epa,
        gb_defra_index=to_int(row.get("air_quality_gb-defra-index")),
        should_go_outside=compute_should_go_outside(wind_kph, us_epa, pm25, pm10),
    )
    return weather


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
