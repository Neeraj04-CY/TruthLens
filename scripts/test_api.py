from __future__ import annotations

import json
from urllib import request


URL = "http://127.0.0.1:8000/analyze"


sample_payload = {
    "text": (
        "Asha was in Delhi at 8 PM.\n"
        "Asha was not in Delhi at 8 PM.\n"
        "Asha was in Mumbai at 8 PM."
    )
}


def main() -> None:
    body = json.dumps(sample_payload).encode("utf-8")
    req = request.Request(
        URL,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )

    with request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
