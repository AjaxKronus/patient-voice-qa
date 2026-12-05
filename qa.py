import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent
BROWSER_SETTINGS = (
    "LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET", "DEEPGRAM_API_KEY"
)


def read_local_settings():
    settings = {}
    path = ROOT / ".env"
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, separator, value = line.partition("=")
            if separator and name.strip() in BROWSER_SETTINGS:
                settings[name.strip()] = value.strip().strip("\"'")
    return {name: os.environ.get(name, settings.get(name, "")).strip()
            for name in BROWSER_SETTINGS}


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def check_deepgram(key):
    if not key:
        print("DEEPGRAM_API_KEY: missing")
        return 1
    request = Request(
        "https://api.deepgram.com/v1/auth/token",
        headers={"Authorization": f"Token {key}"},
    )
    try:
        with build_opener(NoRedirects()).open(request, timeout=15) as response:
            print(f"Deepgram authentication succeeded (HTTP {response.status}).")
    except HTTPError as error:
        print(f"Deepgram authentication check returned HTTP {error.code}.")
        return 1
    except (URLError, TimeoutError, ValueError):
        print("Deepgram authentication check failed to connect or load the key.")
        return 1
    return 0


def evaluate(scenario):
    return scenario["expected"].casefold() in scenario["reply"].casefold()


def run(output):
    scenarios = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8-sig"))
    results = [(scenario, evaluate(scenario)) for scenario in scenarios]
    failed = [scenario for scenario, passed in results if not passed]
    lines = [
        "# Patient Voice QA mock report",
        "",
        "Source: provisional synthetic text fixtures. No live audio or receptionist was evaluated.",
        "",
        f"{len(results) - len(failed)} passed, {len(failed)} flagged.",
        "",
        "| Scenario | Result |",
        "| --- | --- |",
    ]
    for scenario, passed in results:
        lines.append(f"| {scenario['id']} | {'Pass' if passed else 'Flagged'} |")
    for scenario in failed:
        lines.extend([
            "", f"## {scenario['id']}", "",
            f"- Expected reply to include: {scenario['expected']}",
            f"- Patient: {scenario['patient']}",
            f"- Receptionist: {scenario['reply']}",
        ])
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    unexpected = [
        scenario["id"] for scenario, passed in results
        if passed != scenario["expected_fixture_pass"]
    ]
    print(f"{len(results)} scenarios, {len(failed)} flagged. Report: {output}")
    if unexpected:
        print("Unexpected fixture results: " + ", ".join(unexpected))
    return int(bool(unexpected))


def main():
    parser = argparse.ArgumentParser(description="Offline Patient Voice QA")
    parser.add_argument("--output", type=Path, default=ROOT / "mock-report.md")
    parser.add_argument("--check-config", action="store_true")
    parser.add_argument("--check-deepgram", action="store_true")
    args = parser.parse_args()
    if args.check_deepgram:
        return check_deepgram(read_local_settings()["DEEPGRAM_API_KEY"])
    if args.check_config:
        settings = read_local_settings()
        for name, present in settings.items():
            print(f"{name}: {'set' if present else 'missing'}")
        return int(not all(settings.values()))
    return run(args.output)


if __name__ == "__main__":
    raise SystemExit(main())
