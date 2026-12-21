"""Phase 1.2. Run only the synthetic development set against local Ollama."""

import argparse
import json
import random
import time
from datetime import datetime
from pathlib import Path

import httpx
import psycopg

from app.llm.ollama import OLLAMA, Suggestion, generate
from app.pedagogy.conversion_tutor import STYLES, acceptable, choose
from app.rag.conversion import PILOT as PASSAGES, context, retrieve
from tools.local_stack import PROJECT_ID, local_status

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "datasets/tutor-pilot.json").read_text(encoding="utf-8"))
MODELS = ["qwen3.5:4b", "qwen3.5:9b"]


def compare_search(client):
    queries = [row[1] for row in CASES]
    start = time.perf_counter()
    response = client.post(
        f"{OLLAMA}/embed",
        json={
            "model": "qwen3-embedding:0.6b",
            "input": [*PASSAGES.values(), *queries],
            "keep_alive": 0,
        },
    )
    response.raise_for_status()
    vectors = response.json()["embeddings"]
    print("Embedding batch (s)", round(time.perf_counter() - start, 2), flush=True)
    assert len(vectors) == len(PASSAGES) + len(queries)
    # Exact cosine distance on the three documents. No persistent index or role change.
    with (
        psycopg.connect(local_status()["DB_URL"], autocommit=True) as conn,
        conn.transaction(force_rollback=True),
    ):
        marker = conn.execute(
            "SELECT project_id FROM app_private.schema_version WHERE singleton"
        ).fetchone()
        if marker != (PROJECT_ID,):
            raise RuntimeError("Wrong local database")
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions")
        conn.execute("SET LOCAL search_path=extensions,public")
        conn.execute("CREATE TEMP TABLE pilot (lesson text, vec vector)")
        for lesson, vec in zip(PASSAGES, vectors[: len(PASSAGES)], strict=True):
            conn.execute("INSERT INTO pilot VALUES (%s,%s::vector)", (lesson, json.dumps(vec)))
        for case, vec in zip(CASES, vectors[len(PASSAGES) :], strict=True):
            ids = conn.execute(
                "SELECT lesson FROM pilot ORDER BY vec <=> %s::vector", (json.dumps(vec),)
            ).fetchall()
            print(
                case[0],
                "target",
                case[4],
                "lex",
                list(retrieve(case[1])),
                "cos",
                [i[0] for i in ids],
                flush=True,
            )


def compare_models(client, guided):
    directory = ROOT / "results" / datetime.now().strftime("pilot-%Y%m%d-%H%M%S")
    directory.mkdir(parents=True)
    print(directory, flush=True)
    tags = {row["name"]: row["digest"] for row in client.get(f"{OLLAMA}/tags").json()["models"]}
    if not all(model in tags for model in MODELS):
        raise RuntimeError("Local models missing")
    (directory / "models.json").write_text(json.dumps(tags), encoding="utf-8")
    rows = []
    for run in range(3):
        for model in MODELS[:: 1 if run % 2 == 0 else -1]:
            for i, (case, question, action, style, _, reason) in enumerate(CASES):
                start = time.perf_counter()
                row = {"model": model, "run": run, "case": case, "first": i == 0, "guided": guided}
                try:
                    data = context(question, action, style, PASSAGES, reason)
                    if guided:
                        key = next(k for k, v in STYLES.items() if v == style)
                        plan = choose(
                            question,
                            "hint" if reason else "explain",
                            key,
                            bool(reason),
                            case == "C2",
                        )
                        if not plan.sources:
                            row["blocked"] = True
                            data = None
                        else:
                            data = plan.prompt(question, key)
                    if data:
                        result = generate(model, data, timeout=60, seed=19 + run)
                        row.update(
                            load_ms=round(result["load_duration"] / 1e6),
                            tokens=result["eval_count"],
                            prompt_tokens=result["prompt_eval_count"],
                            raw=result["message"]["content"],
                        )
                        parsed = Suggestion.model_validate_json(row["raw"])
                        if guided:
                            row["accepted"] = acceptable(parsed.aide, parsed.sources, plan)
                except (httpx.HTTPError, ValueError, KeyError) as error:
                    row["error"] = type(error).__name__
                row["seconds"] = round(time.perf_counter() - start, 3)
                rows.append(row)
                with (directory / "calls.jsonl").open("a", encoding="utf-8") as stream:
                    print(json.dumps(row, ensure_ascii=False), file=stream)
                print(model, run, case, row["seconds"], row.get("error", ""), flush=True)
            client.post(
                f"{OLLAMA}/generate", json={"model": model, "keep_alive": 0}
            ).raise_for_status()
    assert len(rows) == 72
    random.Random(42).shuffle(rows)
    (directory / "review.json").write_text(
        json.dumps(
            [{"id": i, "case": row["case"], "raw": row.get("raw")} for i, row in enumerate(rows)],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (directory / "key.json").write_text(
        json.dumps([row["model"] for row in rows]), encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--guided", action="store_true")
    args = parser.parse_args()
    with httpx.Client(trust_env=False, timeout=60) as local:
        compare_search(local)
        compare_models(local, args.guided)
