from pathlib import Path

import pytest

from match_offer import (
    Match,
    compare,
    cv_language,
    find_mentions,
    find_skills,
    language_of,
    other_spelling,
    plain,
    read_skills,
    report,
)

SKILLS: dict[str, list[str]] = {
    "Power BI": ["Power BI"],
    "Tableau": ["Tableau"],
    "Dashboards": ["Dashboards", "tableau de bord"],
    "Data Quality": ["Data Quality", "qualité des données"],
    "CI/CD": ["CI/CD"],
    "LLM": ["LLM"],
    "Git": ["Git"],
    "C": ["C"],
    "C++": ["C++"],
    "R": ["R"],
    "Go": ["Go"],
}


def found(text: str) -> set[str]:
    return set(find_skills(text, SKILLS))


def test_a_space_a_hyphen_or_nothing_between_two_words() -> None:
    assert found("PowerBI, power-bi and Power BI") == {"Power BI"}
    assert len(find_skills("CI/CD, CI CD, cicd", SKILLS)["CI/CD"]) == 3


def test_a_final_s_and_missing_accents() -> None:
    assert found("des LLMs") == {"LLM"}
    assert found("la qualite des donnees") == {"Data Quality"}


def test_a_longer_spelling_wins() -> None:
    assert found("un tableau de bord") == {"Dashboards"}
    assert found("Tableau Desktop") == {"Tableau"}


def test_a_skill_is_a_whole_word() -> None:
    assert found("GitHub, digital, Rust, Google") == set()
    assert found("git") == {"Git"}


def test_one_and_two_letter_names() -> None:
    assert found("C++, C# and R&D") == {"C++"}
    assert found("C, R, Go") == {"C", "R", "Go"}
    assert found("go to market, c'est") == set()


def test_a_french_data_size_is_not_the_go_language() -> None:
    assert found("migration de 500+ Go, au-delà de 5 Go, 1,5 Go/jour, 200 Mo") == set()
    assert found("500 Go de données, développement en Go") == {"Go"}


def test_language_of_the_offer() -> None:
    assert language_of("Vous développez les pipelines de données pour nous") == "fr"
    assert language_of("You will build the data pipelines for our team") == "en"


def test_compare_sorts_the_skills_of_the_offer(tmp_path: Path) -> None:
    tex: Path = tmp_path / "cv.tex"
    tex.write_text(
        "\\usepackage[english]{babel}\n"
        "\\begin{document}\n"
        "\\item \\B{DevOps:} Git, CI/CD\n"
        "%% Reserve\n"
        "% \\item Power BI\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    result: dict[str, list[Match]] = compare("Git, git, PowerBI and LLMs", tex, SKILLS)
    assert [(m.name, m.mentions, m.lines) for m in result["page"]] == [("Git", 2, [3])]
    assert [(m.name, m.lines) for m in result["reserve"]] == [("Power BI", [5])]
    assert [m.name for m in result["missing"]] == ["LLM"]
    assert cv_language(tex) == "en"


def test_a_mention_keeps_the_accents_and_its_place() -> None:
    text: str = "déjà : qualité des données"
    assert find_mentions(text, SKILLS) == {
        "Data Quality": [(text.index("qualité"), "qualité des données")]
    }


def test_a_search_for_one_spelling_that_misses_the_other() -> None:
    assert other_spelling(["Natural Language Processing"], ["NLP"]) == (
        "Natural Language Processing",
        "NLP",
    )
    assert other_spelling(["Power BI"], ["PowerBI"]) == ("Power BI", "PowerBI")


def test_spellings_that_find_each_other() -> None:
    assert other_spelling(["Spark"], ["Apache Spark"]) is None
    assert other_spelling(["Apache Spark"], ["Spark", "PySpark"]) is None
    assert other_spelling(["LLM", "ci-cd"], ["LLMs"]) is None
    assert other_spelling(["CI-CD"], ["CI/CD"]) is None
    assert other_spelling(["qualité des données"], ["Qualite des donnees"]) is None
    # one of the spellings of the offer is on the page
    assert other_spelling(["Natural Language Processing", "NLP"], ["NLP"]) is None


def test_the_report_names_the_other_spelling(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tex: Path = tmp_path / "cv.tex"
    tex.write_text(
        "\\begin{document}\n\\item NLP, Git\n\\end{document}\n", encoding="utf-8"
    )
    skills: dict[str, list[str]] = {
        "NLP": ["NLP", "Natural Language Processing"],
        "Git": ["Git"],
    }
    offer: str = "Git and Natural Language Processing"
    result: dict[str, list[Match]] = compare(offer, tex, skills)
    assert [m.spelling for m in result["page"]] == [
        None,
        ("Natural Language Processing", "NLP"),
    ]
    report("offer.txt", tex, result)
    printed: str = capsys.readouterr().out
    assert "written another way than in the offer (1)" in printed
    assert "the CV says NLP" in printed


def test_the_skills_file_has_no_spelling_twice() -> None:
    skills: dict[str, list[str]] = read_skills(
        Path(__file__).resolve().parents[1] / "scripts" / "skills.txt"
    )
    owner: dict[str, str] = {}
    for name, spellings in skills.items():
        for spelling in spellings:
            key: str = plain(spelling).lower()
            assert owner.setdefault(key, name) == name, f"'{spelling}' is listed twice"
    assert len(skills) > 150
