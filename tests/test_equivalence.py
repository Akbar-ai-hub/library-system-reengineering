"""Differential test: the same seeded random workload is replayed on upstream backend.py and on the
refactored compatibility API; every return value and the final database content must be identical.
Inputs that trigger the documented defects D1-D3 (quotes, %, _, overlapping author names) are excluded,
because there the behaviour is intentionally different (see test_known_defects.py)."""
import random

AUTHORS = ["Ruskin Bond", "George Orwell", "Virginia Woolf", "Abai Kunanbaiuly", "Mukhtar Auezov"]
GENRES = ["Fiction", "Drama", "Poetry", "Satire", "History"]
WORDS = ["Blue", "River", "Steppe", "Night", "Song", "Road", "Eighty-Four", "Garden"]


def _workload(lib, seed=7, steps=400):
    rng = random.Random(seed)
    log = []
    titles = []
    for _ in range(steps):
        r = rng.random()
        if r < 0.35 or not titles:
            title = " ".join(rng.sample(WORDS, rng.randint(1, 3)))
            titles.append(title)
            author = rng.choice(AUTHORS)
            log.append(lib.newBook(title, author.lower() if rng.random() < 0.2 else author,
                                   rng.choice(GENRES), rng.choice(["1A", "2B", "3C"])))
        elif r < 0.5:
            log.append(lib.borrowBook(rng.choice(titles), rng.choice(["Aigerim", "Bolat", ""])))
        elif r < 0.6:
            log.append(lib.returnBook(rng.choice(titles)))
        elif r < 0.68:
            log.append(lib.deleteBook(rng.choice(titles)))
        elif r < 0.78:
            log.append(lib.searchByName(rng.choice(WORDS + ["", "o"])[:4]))
        elif r < 0.86:
            log.append(lib.searchByAuthor(rng.choice(AUTHORS)))
        elif r < 0.94:
            log.append(lib.searchByGenre(rng.choice(GENRES)))
        else:
            ident = rng.randint(0, 7)
            log.append((lib.author(ident), lib.genre(ident)))
    log.append(lib.searchByName(""))
    return log


def test_random_workload_identical(tmp_path, monkeypatch):
    from conftest import _close, _open
    logs = {}
    for impl in ("legacy", "refactored"):
        workdir = tmp_path / impl
        workdir.mkdir()
        lib = _open(impl, workdir, monkeypatch)
        logs[impl] = _workload(lib)
        _close(lib)
    legacy, refactored = logs["legacy"], logs["refactored"]
    assert len(legacy) == len(refactored) > 400
    for step, (a, b) in enumerate(zip(legacy, refactored)):
        assert a == b, f"divergence at step {step}: legacy={a!r} refactored={b!r}"


def test_workload_is_meaningful(tmp_path, monkeypatch):
    from conftest import _close, _open
    lib = _open("refactored", tmp_path, monkeypatch)
    log = _workload(lib)
    _close(lib)
    non_empty_results = [x for x in log if isinstance(x, list) and x]
    assert len(non_empty_results) > 50
    assert any(row[4] not in ("NONE",) for res in non_empty_results for row in res)   # borrowed rows seen
