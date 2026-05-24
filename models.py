import enum
from sqlalchemy import Column, Integer, String, Float, Date, Time, Enum as SAEnum
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class WindDirection(enum.Enum):
    N = "N"
    NNE = "NNE"
    NE = "NE"
    ENE = "ENE"
    E = "E"
    ESE = "ESE"
    SE = "SE"
    SSE = "SSE"
    S = "S"
    SSW = "SSW"
    SW = "SW"
    WSW = "WSW"
    W = "W"
    WNW = "WNW"
    NW = "NW"
    NNW = "NNW"


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    country = Column(String(100), nullable=False, index=True)
    wind_degree = Column(Integer)
    wind_kph = Column(Float)
    wind_direction = Column(SAEnum(WindDirection, name="wind_direction_enum", native_enum=False, length=3))
    last_updated = Column(Date, nullable=False, index=True)
    sunrise = Column(Time)

    air_quality_co = Column(Float)
    air_quality_ozone = Column(Float)
    air_quality_no2 = Column(Float)
    air_quality_so2 = Column(Float)
    air_quality_pm2_5 = Column(Float)
    air_quality_pm10 = Column(Float)
    air_quality_us_epa_index = Column(Integer)
    air_quality_gb_defra_index = Column(Integer)
