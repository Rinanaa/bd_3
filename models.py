import enum
from sqlalchemy import Column, Integer, String, Float, Date, Time, Boolean, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import declarative_base, relationship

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

    air_quality = relationship(
        "AirQuality",
        uselist=False,
        cascade="all, delete-orphan",
        backref="weather",
    )


class AirQuality(Base):
    __tablename__ = "air_quality"

    id = Column(Integer, primary_key=True, autoincrement=True)
    weather_id = Column(
        Integer,
        ForeignKey("weather_records.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    co = Column(Float)
    ozone = Column(Float)
    no2 = Column(Float)
    so2 = Column(Float)
    pm2_5 = Column(Float)
    pm10 = Column(Float)
    us_epa_index = Column(Integer)
    gb_defra_index = Column(Integer)

    # Чи варто йти на вулицю — обчислюється Python-функцiєю в main.py.
    # Дефолт у БД — true (якщо щось не записано, припускаємо що йти можна).
    should_go_outside = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
