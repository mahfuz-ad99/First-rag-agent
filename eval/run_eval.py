import json, re, sys, time
sys.path.insert(0, ".")
from deepeval.models import DeepEvalBaseLLM
from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase
from llama_index.core import Settings
from rag import ask  # also sets up Gemini


def with_retry(fn, *args):
    """Call fn; if Google says rate limit (429) or busy (503), wait and retry."""
    for _ in range(8):
        try:
            return fn(*args)
        except Exception as e:
            if "429" in str(e) or "503" in str(e):
                print("   rate limit or busy, waiting 50s...")
                time.sleep(50)
            else:
                raise
    raise RuntimeError("Gave up after repeated rate-limit errors")


class GeminiJudge(DeepEvalBaseLLM):
    def load_model(self):
        return Settings.llm

    @staticmethod
    def _clean(text: str) -> str:
        # double any backslash that is not a valid JSON escape
        return re.sub(r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})', r'\\\\', text)

    def generate(self, prompt: str) -> str:
        out = with_retry(lambda p: str(self.load_model().complete(p)), prompt)
        time.sleep(6)  # about 10 calls per minute, under the limit of 15
        return self._clean(out)

    async def a_generate(self, prompt: str) -> str:
        response = await self.load_model().acomplete(prompt)
        return self._clean(str(response))

    def get_model_name(self):
        return "gemini-judge"


judge = GeminiJudge()
faith = FaithfulnessMetric(threshold=0.9, model=judge, async_mode=False)
relev = AnswerRelevancyMetric(threshold=0.85, model=judge, async_mode=False)

REFUSAL = "couldn't find that in the course notes"
questions = json.load(open("eval/questions.json", encoding="utf-8"))
results = []


def measure_safe(metric, case):
    """Run a metric; if the judge returns broken JSON, retry, then give up with None."""
    for attempt in range(3):
        try:
            metric.measure(case)
            return metric.score
        except ValueError as e:
            print(f"   judge gave invalid JSON, retry {attempt + 1}/3")
            time.sleep(5)
    return None


for item in questions:
    answer, sources = with_retry(ask, item["q"])
    contexts = [text for _, text in sources]
    row = {"q": item["q"], "type": item["type"], "answer": answer}

    if item["type"] == "out_of_scope":
        row["refused"] = REFUSAL in answer.lower()      # exact check
    else:
        case = LLMTestCase(input=item["q"], actual_output=answer,
                           retrieval_context=contexts)
        row["faithfulness"] = measure_safe(faith, case)
        row["relevancy"] = measure_safe(relev, case)

    results.append(row)
    print(row["type"], item["q"][:50])
    # save after every question so a crash never loses progress
    json.dump(results, open("eval/results.json", "w", encoding="utf-8"), indent=2)
    time.sleep(6)


def avg(rows, key):
    vals = [r[key] for r in rows if r.get(key) is not None]
    failed = len(rows) - len(vals)
    mean = sum(vals) / len(vals) if vals else float("nan")
    return mean, failed


for kind in ("easy", "hard", "out_of_scope"):
    rows = [r for r in results if r["type"] == kind]
    if not rows:
        continue
    if kind == "out_of_scope":
        print(kind, "refused:", sum(r["refused"] for r in rows), "/", len(rows))
    else:
        f, f_fail = avg(rows, "faithfulness")
        v, v_fail = avg(rows, "relevancy")
        print(f"{kind}: faithfulness {f:.2f} ({f_fail} unscored), "
              f"relevancy {v:.2f} ({v_fail} unscored)")