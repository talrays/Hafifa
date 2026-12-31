CSV_HEADER = "date,city,PM2.5,NO2,CO2"


def air_quality_csv(*rows: str, header: str = CSV_HEADER) -> bytes:
    return ("\n".join((header, *rows)) + "\n").encode()


def city_rows(prefix: str, count: int, date: str = "2024-11-20") -> list[str]:
    return [f"{date},{prefix}{i},10,20,2" for i in range(count)]
