from check_ats import lone_dates


def test_a_date_on_the_line_of_its_job() -> None:
    assert lone_dates("Data Engineer 09/2023 - 08/2026\nPhishGuard | Python 2026") == []


def test_dates_away_from_their_job() -> None:
    text: str = (
        "Data Engineer\n 09/2023 - 08/2026 \nACO\n2023\nSchool\n2021 \u2013 2023"
    )
    assert lone_dates(text) == ["09/2023 - 08/2026", "2023", "2021 \u2013 2023"]


def test_a_number_that_is_not_a_date() -> None:
    assert lone_dates("1500\n745\n+33 2024\n2024 / 2025 results") == []
