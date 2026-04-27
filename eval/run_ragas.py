import argparse
import json
import os
from pathlib import Path

import pandas as pd
from datasets import Dataset
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

from app.query import query


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def main() -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Run RAGAS evaluation locally.")
    parser.add_argument(
        "--evalset",
        default=str(Path(__file__).with_name("evalset.jsonl")),
        help="Path to evalset JSONL (question + ground_truths).",
    )
    parser.add_argument(
        "--out",
        default=str(Path(__file__).with_name("report.csv")),
        help="Output CSV path for per-sample metric scores.",
    )
    args = parser.parse_args()

    evalset_path = Path(args.evalset)
    out_path = Path(args.out)

    rows = load_jsonl(evalset_path)
    for r in rows:
        q = r["question"]
        res = query(q)
        r["answer"] = res["answer"]
        r["contexts"] = res.get("contexts", [])
        # RAGAS v0.4.x expects `reference` for metrics like context_precision/recall.
        if "reference" not in r:
            gts = r.get("ground_truths") or []
            r["reference"] = gts[0] if gts else ""

    dataset = Dataset.from_list(rows)

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.0,
    )
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
        llm=llm,
        embeddings=embeddings,
    )

    df = result.to_pandas()
    df.to_csv(out_path, index=False, encoding="utf-8")

    # Print a small summary for quick feedback
    means = df.mean(numeric_only=True).to_dict()
    print("Saved:", str(out_path))
    print("Mean scores:", {k: round(v, 4) for k, v in means.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

