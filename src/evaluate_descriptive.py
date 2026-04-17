import os
import argparse
import pandas as pd
import json
from pydantic import ValidationError
from pathlib import Path

from schemas import make_evaluation_schema  # type: ignore
from clients import LLMClient, ProviderConfig  # type: ignore
from utils.helpers import (
    discover_roll_numbers,
    get_question_config,
    get_system_prompt,
)
from tqdm import tqdm
from dotenv import load_dotenv
import concurrent.futures

import logging


# Load .env
load_dotenv()

# Base paths: repository root (one level above this `src/` package) and data dir
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def main():
    parser = argparse.ArgumentParser(description="Generic LLM descriptive evaluator")
    parser.add_argument(
        "question_number", type=int, help="Question number (e.g., 2, 14, 21)"
    )
    parser.add_argument(
        "--provider",
        type=str,
        default="google",
        choices=["openai", "anthropic", "google", "huggingface", "local"],
        help="LLM provider",
    )
    parser.add_argument(
        "--model", type=str, default="gemini-2.5-flash", help="Model name"
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of worker threads to evaluate students in parallel (default: 4)",
    )
    parser.add_argument("--single-file", type=str, default=None)
    parser.add_argument("--out", type=str, default=None)
    args = parser.parse_args()

    q_num_str = str(args.question_number).zfill(2)

    answer_key_name = f"Question_{q_num_str}_Answer_key.txt"
    submissions_name = f"Submissions_{q_num_str}"
    output_csv = args.out or f"results_question_{q_num_str}_generic.csv"

    answer_key_path = DATA_DIR / answer_key_name
    submissions_path = DATA_DIR / submissions_name

    # Validate presence of answer key and submissions directory in the new `data/` layout
    if not answer_key_path.exists():
        logging.error("Answer key file not found at '%s'", answer_key_path)
        return
    if args.single_file:
        # allow either absolute/relative paths or a filename relative to data/
        single_file_path = Path(args.single_file)
        if not single_file_path.exists():
            alt = DATA_DIR / args.single_file
            if alt.exists():
                single_file_path = alt
            else:
                logging.error(
                    "single-file path '%s' does not exist (tried %s and %s).",
                    args.single_file,
                    args.single_file,
                    alt,
                )
                return
    else:
        if not submissions_path.is_dir():
            logging.error("Submissions directory not found at '%s'", submissions_path)
            return

    with open(answer_key_path, "r", encoding="utf-8") as f:
        rubric = f.read()

    # Load max_marks from data/config.json
    try:
        q_cfg = get_question_config(DATA_DIR, q_num_str)
    except (FileNotFoundError, KeyError) as e:
        logging.error("%s", e)
        return
    max_marks = float(q_cfg["max_marks"])
    logging.info("Question %s: max marks = %s (from config.json)", q_num_str, max_marks)

    EvalSchema = make_evaluation_schema(max_marks)
    system_prompt = get_system_prompt(rubric, max_marks)

    provider_cfg = ProviderConfig(
        provider=args.provider,
        model=args.model,
        temperature=0.0,
        json_schema=EvalSchema,
    )
    try:
        client = LLMClient.from_env(provider_cfg)
    except Exception as e:
        logging.error("Error initializing provider '%s': %s", args.provider, e)
        return

    # If the client discovered a requests-per-minute limit, print an advisory
    rpm = getattr(client, "_rpm", 0)
    if rpm:
        est_lat = float(os.getenv("LLM_ESTIMATED_LATENCY_SEC", "30"))
        recommended_workers = max(1, int((rpm / 60.0) * est_lat))
        logging.info(
            "Provider RPM limit detected: %s RPM. Estimated latency: %ss.", rpm, est_lat
        )
        logging.info(
            "Recommended workers to approach full utilization: %s. You set --workers=%s.",
            recommended_workers,
            args.workers,
        )

    results = []

    def evaluate_answer(answer: str):
        if not answer.strip():
            return {"score": 0.0, "breakdown": "Submission was empty."}
        if args.dry_run:
            preview = {
                "provider": args.provider,
                "model": args.model,
                "system_prompt": system_prompt[:400]
                + ("..." if len(system_prompt) > 400 else ""),
                "student_answer_sample": answer[:400]
                + ("..." if len(answer) > 400 else ""),
            }
            logging.info(json.dumps(preview, indent=2, ensure_ascii=False))
            return None
        data = client.generate_json(
            system_prompt,
            f"Student's Answer:\n---\n{answer}\n---",
            schema=EvalSchema,
        )
        try:
            if isinstance(data, dict) and "score" in data and "breakdown" in data:
                parsed = EvalSchema.model_validate(data)
                return {"score": float(parsed.score), "breakdown": parsed.breakdown}
        except ValidationError:
            pass
        # If parsing failed, save the raw output for inspection and include
        # a pointer to the diagnostic in the breakdown field.
        os.makedirs("parse_failures", exist_ok=True)
        # Create a safe filename using a small hash of the content
        import hashlib

        h = hashlib.sha256(
            json.dumps({"answer": answer, "raw": data}, ensure_ascii=False).encode(
                "utf-8"
            )
        )
        diag_name = f"parse_fail_{h.hexdigest()[:10]}.json"
        diag_path = os.path.join("parse_failures", diag_name)
        try:
            with open(diag_path, "w", encoding="utf-8") as fd:
                json.dump(
                    {"answer": answer, "raw": data}, fd, ensure_ascii=False, indent=2
                )
        except Exception as e:
            diag_path = f"(failed to write diagnostic: {e})"

        return {
            "score": 0.0,
            "breakdown": f"Could not parse model output. See diagnostic: {diag_path}",
        }

    if args.single_file:
        file_path = str(single_file_path)
        with open(file_path, "r", encoding="utf-8") as f:
            answer = f.read()
        evaluation = evaluate_answer(answer)
        if evaluation is None:
            return
        results.append(
            {
                "roll_number": os.path.basename(file_path),
                f"marks_q{q_num_str}": evaluation["score"],
                f"breakdown_q{q_num_str}": evaluation["breakdown"],
            }
        )
    else:
        all_roll_numbers = discover_roll_numbers(submissions_path)
        if not all_roll_numbers:
            logging.error("No submission files found in '%s'", submissions_path)
            return
        print(
            f"Processing {len(all_roll_numbers)} students with {args.workers} workers..."
        )

        # Define per-student work. Each worker will evaluate all submissions
        # for a single student sequentially and return the best evaluation.
        def process_student(roll_no: str):
            submission_files = [
                f
                for f in os.listdir(submissions_path)
                if f.lower().startswith(roll_no.lower()) and f.lower().endswith(".md")
            ]
            best_score = -1.0
            best_eval = {"score": 0.0, "breakdown": "Not Attempted"}
            for submission_file in submission_files:
                file_path = os.path.join(submissions_path, submission_file)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        answer = f.read()
                except Exception as e:
                    logging.warning(
                        "Could not read file %s. Skipping. Error: %s", file_path, e
                    )
                    continue
                evaluation = evaluate_answer(answer)
                if evaluation is None:
                    # dry-run triggered a print and returned None
                    return None
                try:
                    score_val = float(evaluation.get("score", 0.0))
                except Exception:
                    score_val = 0.0
                if score_val > best_score:
                    best_score = score_val
                    best_eval = evaluation

            return {
                "roll_number": roll_no,
                f"marks_q{q_num_str}": best_eval["score"],
                f"breakdown_q{q_num_str}": best_eval["breakdown"],
            }

        # Use ThreadPoolExecutor to evaluate multiple students concurrently.
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futures = {ex.submit(process_student, rn): rn for rn in all_roll_numbers}
            with tqdm(total=len(all_roll_numbers), desc="Evaluating Students") as pbar:
                for fut in concurrent.futures.as_completed(futures):
                    rn = futures[fut]
                    try:
                        item = fut.result()
                    except Exception as e:
                        logging.exception("Error evaluating student %s: %s", rn, e)
                        item = {
                            "roll_number": rn,
                            f"marks_q{q_num_str}": 0.0,
                            f"breakdown_q{q_num_str}": f"Error: {e}",
                        }
                    if item is None:
                        # dry-run; process exited early
                        return
                    results.append(item)
                    pbar.update(1)

    df = pd.DataFrame(results)
    df.to_csv(output_csv, index=False)
    logging.info("Evaluation complete for Question %s.", q_num_str)
    logging.info("Results saved to '%s'.", output_csv)


if __name__ == "__main__":
    import logging as _logging

    _logging.basicConfig(level=_logging.INFO, format="%(levelname)s: %(message)s")
    main()
