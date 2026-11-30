"""Measure API response time to verify NFR-01.

NFR-01 states that the system shall return a sentiment prediction within
2 seconds for a single review of up to 500 characters, excluding initial
model loading, and that this is verified by measuring the response time
across 30 individual requests.

The service must already be running before this script is started, so that
model loading is excluded from the measurement:

    uvicorn api:app --app-dir src
    python scripts/measure_response_time.py

Results are printed and written to evidence/week-08/nfr-01-response-times.txt.
"""

import statistics
import sys
import time
from pathlib import Path

import httpx

BASE_URL = "http://127.0.0.1:8000"
REQUESTS_PER_CASE = 30
TARGET_SECONDS = 2.0

SHORT_REVIEW = "Ürün çok kaliteli ve hızlı teslim edildi."

LONG_REVIEW = (
    "Ürünü yaklaşık iki haftadır kullanıyorum ve genel olarak memnunum. "
    "Kargo beklediğimden hızlı geldi, paketleme özenliydi, kutunun içinde "
    "herhangi bir hasar yoktu. Malzeme kalitesi fiyatına göre gayet iyi, "
    "görseldekiyle birebir aynı. Tek sorun kullanım kılavuzunun sadece "
    "İngilizce olması, Türkçe açıklama olsaydı kurulum daha kolay olurdu. "
    "Bir de şarj süresi tanıtımda yazandan biraz uzun sürüyor. Buna rağmen "
    "fiyat performans açısından tavsiye ederim, aynı bütçede daha iyisini "
    "bulmak zor."
)


def measure(client: httpx.Client, text: str) -> list[float]:
    """Send one warm-up request, then time REQUESTS_PER_CASE requests."""
    client.post("/predict", json={"text": text})  # warm-up, not recorded

    durations = []
    for _ in range(REQUESTS_PER_CASE):
        start = time.perf_counter()
        response = client.post("/predict", json={"text": text})
        durations.append(time.perf_counter() - start)
        response.raise_for_status()
    return durations


def summarise(name: str, text: str, durations: list[float]) -> list[str]:
    within = sum(1 for d in durations if d <= TARGET_SECONDS)
    return [
        f"{name}",
        f"  Review length       : {len(text)} characters",
        f"  Requests measured   : {len(durations)}",
        f"  Minimum             : {min(durations):.3f} s",
        f"  Median              : {statistics.median(durations):.3f} s",
        f"  Mean                : {statistics.fmean(durations):.3f} s",
        f"  Maximum             : {max(durations):.3f} s",
        f"  Within {TARGET_SECONDS:.0f} s target  : {within}/{len(durations)}",
        "",
    ]


def main() -> int:
    try:
        # trust_env=False so that a system proxy does not intercept 127.0.0.1
        with httpx.Client(base_url=BASE_URL, timeout=30.0, trust_env=False) as client:
            model_name = client.post(
                "/predict", json={"text": SHORT_REVIEW}
            ).json()["model_name"]

            lines = [
                "NFR-01 response time measurement",
                "================================",
                f"Endpoint : {BASE_URL}/predict",
                f"Model    : {model_name}",
                f"Target   : a prediction within {TARGET_SECONDS:.0f} s for a review of up to 500 characters",
                "Note     : the service was already running, so model loading is excluded.",
                "",
            ]
            lines += summarise("Short review", SHORT_REVIEW, measure(client, SHORT_REVIEW))
            lines += summarise("Long review (near the 500-character bound)", LONG_REVIEW, measure(client, LONG_REVIEW))
    except httpx.ConnectError as error:
        print(
            f"Could not reach the service at {BASE_URL} ({error}).\n"
            "Start it in another terminal with:\n"
            "    uvicorn api:app --app-dir src",
            file=sys.stderr,
        )
        return 1

    report = "\n".join(lines)
    print(report)

    output = Path(__file__).parent.parent / "evidence" / "week-08" / "nfr-01-response-times.txt"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(f"Saved to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
