from datetime import datetime

from db import SessionLocal
from models import WeatherRecord


def search():
    country = input("Країна (Enter — будь-яка): ").strip()
    date_str = input("Дата YYYY-MM-DD (Enter — будь-яка): ").strip()

    on_date = None
    if date_str:
        try:
            on_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            print("Невiрна дата")
            return

    session = SessionLocal()
    try:
        q = session.query(WeatherRecord)
        if country:
            q = q.filter(WeatherRecord.country.ilike(country))
        if on_date:
            q = q.filter(WeatherRecord.last_updated == on_date)
        q = q.order_by(WeatherRecord.last_updated.desc()).limit(20)
        results = q.all()

        if not results:
            print("Нiчого не знайдено")
            return

        for r in results:
            aq = r.air_quality
            print()
            print(f"  {r.country} | {r.last_updated} | sunrise={r.sunrise}")
            print(f"    вiтер: {r.wind_kph} kph, напрямок {r.wind_direction.value if r.wind_direction else '?'} ({r.wind_degree} deg)")
            if aq is not None:
                print(f"    повiтря: CO={aq.co} O3={aq.ozone} NO2={aq.no2} SO2={aq.so2}")
                print(f"             PM2.5={aq.pm2_5} PM10={aq.pm10}")
                print(f"             EPA={aq.us_epa_index} DEFRA={aq.gb_defra_index}")
                verdict = "так" if aq.should_go_outside else "нi"
                print(f"    Чи варто йти на вулицю: {verdict}")
    finally:
        session.close()


def menu():
    while True:
        print()
        print("1. Пошук погоди за країною та датою")
        print("0. Вихiд")
        choice = input("> ").strip()
        if choice == "1":
            search()
        elif choice == "0":
            break
        else:
            print("Невiрний вибiр")


if __name__ == "__main__":
    menu()
