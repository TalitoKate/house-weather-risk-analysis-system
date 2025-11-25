#!/usr/bin/env python3


from __future__ import annotations
import argparse, math, os, re, ssl, sys
from typing import Any, Final, Optional, Tuple, List

import certifi, requests
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable, GeocoderServiceError
from requests.exceptions import HTTPError, RequestException

DEFAULT_PDOK:  Final = "https://api.pdok.nl/bzk/locatieserver/search/v3_1/free"
OVERPASS_URL:  Final = "https://overpass-api.de/api/interpreter"
UA:            Final = "nl_postcode_tree_risk/1.0 (+https://github.com/example)"
MAX_ROWS_PDOK: Final = 100
RADIUS_M:      Final = 20  

_POST_RE = re.compile(r"^(\d{4})\s*([A-Z]{2})$")


def _validate(code: str) -> Optional[str]:
    code = code.strip().upper().replace(" ", "")
    return code if _POST_RE.match(code) else None


_PT_RE = re.compile(r"POINT\s*\(\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*\)")


def _coords(doc: dict[str, Any]) -> Optional[Tuple[float, float]]:
    m = _PT_RE.search(doc.get("centroide_ll", ""))
    return (float(m.group(2)), float(m.group(1))) if m else None


def _hav(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6_371_000
    φ1, φ2 = map(math.radians, (lat1, lat2))
    Δφ, Δλ = φ2 - φ1, math.radians(lon2 - lon1)
    a = math.sin(Δφ / 2) ** 2 + math.cos(φ1) * math.cos(φ2) * math.sin(Δλ / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))

def _pdok(post: str, housenr: int, base: str = DEFAULT_PDOK) -> list[dict[str, Any]]:
    hdr = {"User-Agent": UA}

    def _one(rows: Optional[int]) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"q": f"{post} {housenr}"}
        if rows is not None:
            params["rows"] = rows
        r = requests.get(base, params=params, headers=hdr, timeout=10)
        r.raise_for_status()
        return r.json().get("response", {}).get("docs", [])

    try:
        for rows in (MAX_ROWS_PDOK, 50, 20, None):
            try:
                return _one(rows)
            except HTTPError as exc:
                if exc.response.status_code == 400 and rows is not None:
                    continue
                raise
    except RequestException:
        return []


def _nominatim(q: str) -> Tuple[Optional[Tuple[float, float]], Optional[str]]:
    geo = Nominatim(user_agent=UA, ssl_context=ssl.create_default_context(cafile=certifi.where()), timeout=10)
    try:
        loc = geo.geocode(q, exactly_one=True)
        return ((loc.latitude, loc.longitude), loc.address if loc else None)
    except (GeocoderTimedOut, GeocoderUnavailable, GeocoderServiceError):
        return (None, None)


def _op_nodes(lat: float, lon: float, R: int) -> Optional[List[Tuple[float, float]]]:
    q = f"[out:json][timeout:25];node(around:{R},{lat},{lon})[\"natural\"=\"tree\"];out;"
    try:
        els = requests.get(OVERPASS_URL, params={"data": q}, headers={"User-Agent": UA}, timeout=30).json()["elements"]
        return [(e["lat"], e["lon"]) for e in els]
    except Exception:
        return None


def _risk(lat: float, lon: float, trees: List[Tuple[float, float]], R: int) -> int:
    if not trees:
        return 100  # nothing mapped 

    dmin = min(_hav(lat, lon, tlat, tlon) for tlat, tlon in trees)
    P = max(0, 1 - dmin / R)            # proximity factor 0‑1
    C = min(1, len(trees) / 20)         # count factor 0‑1 (caps at 20 trees)
    quads = {int(math.degrees(math.atan2(tlon - lon, tlat - lat)) % 360 // 90) for tlat, tlon in trees}
    K = len(quads) / 4                  # coverage factor 0‑1
    raw = round((0.4 * P + 0.3 * C + 0.3 * K) * 100)  # 0‑100 where 100 =dangerous
    return max(0, 100 - raw)



def risk_score(postcode: str, number: int) -> int:
    code = _validate(postcode)
    if code is None:
        return 0

    docs = _pdok(code, number)
    coords: Optional[Tuple[float, float]] = _coords(docs[0]) if docs else None
    if coords is None:
        coords, _ = _nominatim(f"{code} {number}, Netherlands")
        if coords is None:
            return 0

    lat, lon = coords
    nodes = _op_nodes(lat, lon, RADIUS_M)
    if nodes is None:
        return 0

    return _risk(lat, lon, nodes, RADIUS_M)

def _cli() -> None:
    parser = argparse.ArgumentParser("Tree‑risk score for a Dutch address (radius = 20 m)")
    parser.add_argument("postcode", help="e.g. 1234AB or 1234 AB")
    parser.add_argument("number", type=int, help="House number")
    args = parser.parse_args()

    score = risk_score(args.postcode, args.number)
    print(score)


if __name__ == "__main__":
    try:
        _cli()
    except KeyboardInterrupt:
        sys.exit(1)
