"""Compare pre-answer forecasts on synthetic traces. No student data or model fitting."""

from itertools import product
from statistics import mean

from app.pedagogy.mastery import INITIAL, VERSION, predict, update


def scenarios():
    # One graded program and a distinct quiz. A corrected mistake opens a new task.
    for code, quiz in product((True, False), repeat=2):
        base = [("check", code), ("quiz", quiz)]
        if code and quiz:
            yield base
        else:
            yield [*base, ("transfer", True)]
            for answer in (True, False):
                yield [*base, ("transfer", False), ("transfer", answer)]
    # The original program was supported. Only the independent questions qualify.
    for quiz, answer in product((True, False), repeat=2):
        yield [("quiz", quiz), ("transfer", answer)]


def compare(traces):
    bkt, rate = [], []
    for trace in traces:
        prior, successes = INITIAL, 0
        for n, (form, correct) in enumerate(trace):
            if n:
                bkt.append((predict(prior, form) - correct) ** 2)
                rate.append((successes / n - correct) ** 2)
            prior = update(prior, form, correct)
            successes += correct
    return len(bkt), mean(bkt), mean(rate)


if __name__ == "__main__":
    traces = list(scenarios())
    count, model, baseline = compare(traces)
    print(f"{VERSION} · {len(traces)} parcours synthétiques · {count} prévisions")
    print(f"Score de Brier · BKT {model:.4f} · fréquence observée {baseline:.4f}")
