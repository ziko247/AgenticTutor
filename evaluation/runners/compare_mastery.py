"""Compare pre-answer forecasts on synthetic traces. No student data or model fitting."""

from itertools import product
from math import log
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


def forecasts(traces):
    for trace in traces:
        prior, successes = INITIAL, 0
        for n, (form, correct) in enumerate(trace):
            if n:
                yield correct, predict(prior, form), successes / n, (successes + 1) / (n + 2)
            prior = update(prior, form, correct)
            successes += correct


def scores(actual, probabilities):
    pairs = list(zip(actual, probabilities, strict=True))
    brier = mean((p - y) ** 2 for y, p in pairs)
    # Only the log score needs a floor when the empirical rate is zero or one.
    loss = -mean(log(max(1e-6, p if y else 1 - p)) for y, p in pairs)
    return brier, loss


if __name__ == "__main__":
    traces = list(scenarios())
    actual, bkt, rate, smoothed = zip(*forecasts(traces), strict=True)
    print(f"{VERSION} · {len(traces)} parcours synthétiques · {len(actual)} prévisions")
    for name, values in (("BKT", bkt), ("Fréquence", rate), ("Laplace", smoothed)):
        brier, loss = scores(actual, values)
        print(f"{name} · Brier {brier:.4f} · log loss {loss:.4f}")
    for low, high in ((0, 0.5), (0.5, 0.8), (0.8, 1)):
        group = [(p, y) for p, y in zip(bkt, actual, strict=True) if low <= p < high]
        if group:
            ps, ys = zip(*group, strict=True)
            print(
                f"BKT [{low}, {high}[ · n={len(group)} · prévu {mean(ps):.1%} · observé {mean(ys):.1%}"
            )
