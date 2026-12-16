"""Defects found during reverse engineering (docs/02_current_state_analysis.md).
strict xfail: each test MUST fail on the upstream code (proves the defect is real)
and MUST pass on the refactored code."""
import pytest


@pytest.fixture(autouse=True)
def _defect_expected_on_legacy(request, impl):
    if impl == "legacy":
        request.applymarker(pytest.mark.xfail(strict=True, reason="upstream defect"))


def test_D1_double_quote_in_author_does_not_crash(lib):
    # backend.newBook builds SQL with an f-string: f'... LIKE "{author}"'
    lib.newBook("Some Book", 'Dwayne "The Rock" Johnson', "Bio", "1A")
    assert lib.author(1) == 'Dwayne "The Rock" Johnson'


def test_D1_injection_cannot_change_query(lib):
    lib.newBook("Hamlet", "William Shakespear", "Drama", "1A")
    # payload turns the WHERE clause into: name LIKE "x" OR 1=1 --"
    lib.newBook("Evil", 'x" OR 1=1 --', "Drama", "1A")
    assert lib.author(2) == 'x" OR 1=1 --'          # legacy silently re-uses author 1 instead


def test_D2_wildcard_in_author_name_is_not_a_pattern(lib):
    lib.newBook("Hamlet", "William Shakespear", "Drama", "1A")
    lib.newBook("Unknown play", "W%", "Drama", "1A")  # legacy: LIKE "W%" matches Shakespear
    assert lib.author(2) == "W%"


def test_D3_search_by_author_returns_all_matching_authors(lib):
    lib.newBook("Harry Potter 1", "JK Rowling", "Fantasy", "1A")
    lib.newBook("The Casual Vacancy", "J.K. Rowling", "Drama", "1A")
    assert [r[0] for r in lib.searchByAuthor("Rowling")] == ["Harry Potter 1", "The Casual Vacancy"]
