import requests
import json


base_url = "https://www.nmbu.no/api/search/study-subjects"


output = {}

for course in courses:
    url = f"{base_url}?code={course[0]}"

    print(f"fetching: {url}")

    res = requests.get(url)

    if res.ok and len(res.json().get("data", [])) > 0:
        output[course[0]] = {
            "title": res.json().get("data", {})[0].get("attributes", {}).get("title"),
            "url": "https://www.nmbu.no/" + res.json().get("data", {})[0].get("path", {}).get("alias", "")
        }

    else:
        print(f"failed to get url {url}")

with open("res.json", "w") as f:
    json.dump(output, f)

