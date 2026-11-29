
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
VLESS + Hysteria2 → Ideone + GitHub Gist

Python 3.12
Requirements: requests, urllib3

All credentials are loaded from GitHub Secrets.
"""

import os
import re
import sys
import json
import time
import uuid
import requests
import urllib3

from datetime import datetime
from zoneinfo import ZoneInfo


urllib3.disable_warnings(
    urllib3.exceptions.InsecureRequestWarning
)


# ============================================================
# CONFIGURATION
# ============================================================

IDEONE_ID = os.getenv("IDEONE_ID", "")
IDEONE_AUTOLOGIN = os.getenv("IDEONE_AUTOLOGIN", "")
IDEONE_USERNAME = os.getenv("IDEONE_USERNAME", "")

GIST_TOKEN = os.getenv("GIST_TOKEN", "")
GIST_ID = os.getenv("GIST_ID", "")

GIST_FILENAME = "gistfile1.txt"

IDEONE_URL = "https://ideone.com/submitedit"

GIST_API = "https://api.github.com/gists/"


# ============================================================
# SOURCES
# ============================================================

SOURCES = [
    {
        "url": "https://veenoxcloud3.com",
        "prefix": "Veenox_",
        "hy2": True
    },
    {
        "url": "https://hma5saxtoj.com",
        "prefix": "Nexa_",
        "hy2": True
    },
    {
        "url": "https://su81v447va.com",
        "prefix": "Nexa_",
        "hy2": True
    },
    {
        "url": "https://airhost1.com",
        "prefix": "Mia_",
        "hy2": True
    },
    {
        "url": "https://miamain1.com",
        "prefix": "Mia_",
        "hy2": True
    },
    {
        "url": "https://miagit1.com",
        "prefix": "Mia_",
        "hy2": True
    },
    {
        "url": "https://fredcctt.com",
        "prefix": "Raptor_",
        "hy2": True
    }
]


# ============================================================
# HTTP SESSION
# ============================================================

session = requests.Session()

session.headers.update({
    "User-Agent": "okhttp/4.9.0",
    "Accept": "application/json",
    "Connection": "Keep-Alive"
})


# ============================================================
# LOG
# ============================================================

def log(message):
    print(
        f"[{datetime.now().strftime('%H:%M:%S')}] {message}",
        flush=True
    )


# ============================================================
# CHECK SECRETS
# ============================================================

def check_secrets():

    required = {
        "IDEONE_ID": IDEONE_ID,
        "IDEONE_AUTOLOGIN": IDEONE_AUTOLOGIN,
        "IDEONE_USERNAME": IDEONE_USERNAME,
        "GIST_TOKEN": GIST_TOKEN,
        "GIST_ID": GIST_ID
    }

    missing = [
        name for name, value in required.items()
        if not value.strip()
    ]

    if missing:
        log("ERROR: Missing GitHub Secrets:")
        for name in missing:
            log(f"  - {name}")

        return False

    return True


# ============================================================
# UUID V4
# ============================================================

def uuid_v4():
    return str(uuid.uuid4())


# ============================================================
# HTTP GET
# ============================================================

def http_get(url):

    try:

        response = session.get(
            url,
            timeout=(20, 60),
            verify=False,
            allow_redirects=True
        )

        return {
            "code": response.status_code,
            "body": response.text,
            "error": "",
            "url": response.url,
            "content_type": response.headers.get(
                "Content-Type", ""
            )
        }

    except requests.RequestException as e:

        return {
            "code": 0,
            "body": "",
            "error": str(e),
            "url": url,
            "content_type": ""
        }


# ============================================================
# HTTP POST HYSTERIA2
# ============================================================

def http_hy2(url):

    uid = uuid_v4()

    timestamp = str(
        int(time.time() * 1000)
    )

    # Exact PHP payload:
    # "UUID/TIMESTAMP"

    payload = f'"{uid}/{timestamp}"'

    headers = {
        "User-Agent": "hy2",
        "Content-Type": "application/json; charset=utf-8",
        "Accept": "application/json",
        "Connection": "Keep-Alive"
    }

    try:

        response = session.post(
            url.rstrip("/"),
            data=payload,
            headers=headers,
            timeout=(15, 30),
            verify=False,
            allow_redirects=True
        )

        return {
            "code": response.status_code,
            "body": response.text,
            "error": "",
            "uuid": uid,
            "timestamp": timestamp
        }

    except requests.RequestException as e:

        return {
            "code": 0,
            "body": "",
            "error": str(e),
            "uuid": uid,
            "timestamp": timestamp
        }


# ============================================================
# ADD PREFIX
# ============================================================

def add_prefix(link, prefix):

    if "#" in link:

        base, name = link.split("#", 1)

        if not name.startswith(prefix):
            name = prefix + name

        return base + "#" + name

    return link + "#" + prefix + "config"


# ============================================================
# PROCESS LINKS
# ============================================================

def process_links(text, prefix):

    result = []

    pattern = (
        r'(?:vless|hysteria2|hy2|hysteria)'
        r'://[^\s"\\]+'
    )

    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    for link in matches:

        # VLESS PROCESSING

        if link.lower().startswith("vless://"):

            link = link.replace("6e9", "9e6")

            link = re.sub(
                r'[?&]alpn=[^&]+',
                '',
                link
            )

            link = link.replace("?&", "?")
            link = link.replace("&&", "&")

            if link.endswith("?"):
                link = link[:-1]

        # PREFIX

        link = add_prefix(
            link,
            prefix
        )

        result.append(link)

    return result


# ============================================================
# EXTRACT HYSTERIA2 ADD_CONFIG
# ============================================================

def extract_hy2(response):

    try:
        data = json.loads(response)

    except (ValueError, TypeError):
        return ""

    if not isinstance(data, dict):
        return ""

    if "add_config" not in data:
        return ""

    config = data["add_config"]

    if isinstance(config, str):
        return config

    if isinstance(config, list):

        return "\n".join(
            str(item) for item in config
        )

    return ""


# ============================================================
# IDEONE UPDATE
# ============================================================

def ideone_update(content):

    log("")
    log("=" * 45)
    log("UPDATING IDEONE")
    log("=" * 45)

    cookies = {
        "autologin": IDEONE_AUTOLOGIN,
        "autologin_u": IDEONE_USERNAME
    }

    # PHP CURLOPT_POSTFIELDS array:
    # multipart/form-data

    files = {
        "input": (None, ""),
        "source": (None, content),
        "link": (None, IDEONE_ID),
        "only_save": (None, "true")
    }

    try:

        response = session.post(
            IDEONE_URL,
            cookies=cookies,
            files=files,
            timeout=(15, 30),
            verify=False
        )

        log(f"Ideone HTTP: {response.status_code}")

        if 200 <= response.status_code < 400:

            log("Ideone updated OK")
            log(f"Ideone ID: {IDEONE_ID}")

            return True

        log("Ideone update FAILED")
        log(response.text[:1000])

        return False

    except requests.RequestException as e:

        log(f"Ideone error: {e}")

        return False


# ============================================================
# GITHUB GIST UPDATE
# ============================================================

def gist_update(content):

    log("")
    log("=" * 45)
    log("UPDATING GITHUB GIST")
    log("=" * 45)

    url = GIST_API + GIST_ID

    headers = {
        "Authorization": f"Bearer {GIST_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "VPN-Config-Updater"
    }

    payload = {
        "files": {
            GIST_FILENAME: {
                "content": content
            }
        }
    }

    try:

        response = session.patch(
            url,
            headers=headers,
            json=payload,
            timeout=(15, 45)
        )

        log(f"Gist HTTP: {response.status_code}")

        if response.status_code == 200:

            log("Gist updated OK")
            log(f"Gist ID: {GIST_ID}")
            log(f"File: {GIST_FILENAME}")

            return True

        log("Gist update FAILED")
        log(response.text[:1500])

        return False

    except requests.RequestException as e:

        log(f"Gist error: {e}")

        return False


# ============================================================
# FETCH ALL SOURCES
# ============================================================

def fetch_all_sources():

    all_links = []

    for source in SOURCES:

        url = source["url"]
        prefix = source["prefix"]

        print()
        print("-" * 45)

        log(f"SOURCE: {url}")
        log(f"PREFIX: {prefix}")

        print("-" * 45)

        # ====================================================
        # GET VLESS
        # ====================================================

        log("[GET] VLESS")

        r = http_get(url)

        if r["error"]:

            log(f"GET error: {r['error']}")

        elif 200 <= r["code"] < 400:

            log(f"Final URL: {r['url']}")
            log(f"Content-Type: {r['content_type']}")

            links = process_links(
                r["body"],
                prefix
            )

            count = 0

            for link in links:

                if link.lower().startswith("vless://"):

                    all_links.append(link)
                    count += 1

            log(f"VLESS: {count}")

        else:

            log(f"GET HTTP error: {r['code']}")

        # ====================================================
        # POST HYSTERIA2
        # ====================================================

        if source.get("hy2"):

            log("[POST] HYSTERIA2")

            r = http_hy2(url)

            log(f"HTTP: {r['code']}")

            if r["error"]:

                log(f"POST error: {r['error']}")

            elif 200 <= r["code"] < 400:

                hy2_text = extract_hy2(
                    r["body"]
                )

                if not hy2_text:

                    log("add_config missing or empty")

                else:

                    links = process_links(
                        hy2_text,
                        prefix
                    )

                    count = 0

                    for link in links:

                        if not link.lower().startswith("vless://"):

                            all_links.append(link)
                            count += 1

                    log(f"Hysteria2: {count}")

            else:

                log(f"POST HTTP error: {r['code']}")
                log(r["body"][:500])

    return all_links


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 45)
    print("VLESS + HYSTERIA2 → IDEONE + GIST")
    print("=" * 45)

    if not check_secrets():
        sys.exit(1)

    # ========================================================
    # FETCH
    # ========================================================

    all_links = fetch_all_sources()

    # ========================================================
    # REMOVE DUPLICATES
    # ========================================================

    before_dedup = len(all_links)

    all_links = list(
        dict.fromkeys(all_links)
    )

    duplicates = before_dedup - len(all_links)

    # ========================================================
    # COUNT PROTOCOLS
    # ========================================================

    vless_total = sum(
        1 for link in all_links
        if link.lower().startswith("vless://")
    )

    hy2_total = len(all_links) - vless_total

    # ========================================================
    # URAL TIME
    # ========================================================

    ural_time = datetime.now(
        ZoneInfo("Asia/Yekaterinburg")
    ).strftime("%d.%m.%Y %H:%M:%S")

    # ========================================================
    # HEADER
    # ========================================================

    header = (
        "vless://00000000-0000-0000-0000-000000000000"
        "@127.0.0.1:0?type=none"
        f"#🕒_Ural_Time:_{ural_time}"
    )

    all_links.insert(0, header)

    # ========================================================
    # FINAL CONTENT
    # ========================================================

    content = "\n".join(all_links)

    # ========================================================
    # SAVE LOCAL FILE
    # ========================================================

    with open(
        "configs.txt",
        "w",
        encoding="utf-8"
    ) as f:

        f.write(content)

    # ========================================================
    # STATISTICS
    # ========================================================

    print()
    print("=" * 45)

    log(f"VLESS: {vless_total}")
    log(f"Hysteria2: {hy2_total}")
    log(f"Duplicates removed: {duplicates}")
    log(f"TOTAL UNIQUE: {len(all_links) - 1}")
    log(f"Total lines: {len(all_links)}")
    log(f"Size: {len(content.encode('utf-8'))} bytes")

    print("=" * 45)

    log("configs.txt saved")

    # ========================================================
    # UPDATE IDEONE AND GIST
    # ========================================================

    ideone_ok = ideone_update(content)

    gist_ok = gist_update(content)

    # ========================================================
    # FINAL RESULT
    # ========================================================

    print()
    print("=" * 45)
    log("FINAL RESULT")

    log(
        "Ideone: " +
        ("SUCCESS" if ideone_ok else "FAILED")
    )

    log(
        "Gist: " +
        ("SUCCESS" if gist_ok else "FAILED")
    )

    print("=" * 45)

    session.close()

    # Fail the GitHub Actions job if either update failed.

    if not ideone_ok or not gist_ok:
        sys.exit(1)

    log("ALL UPDATES COMPLETED SUCCESSFULLY")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        log("Interrupted")
        sys.exit(1)

    except Exception as e:
        log(f"FATAL ERROR: {e}")
        sys.exit(1)
