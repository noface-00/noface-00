#!/usr/bin/env python3
"""Elige la escena segun la fecha en Ecuador: arbol de Navidad en diciembre, montanas el resto del año."""
import argparse
import datetime as dt
import os
from zoneinfo import ZoneInfo

import render

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="scene.gif")
ap.add_argument("--demo", action="store_true")
ap.add_argument("--month", type=int, help="forzar un mes (para probar)")
a = ap.parse_args()
month = a.month or dt.datetime.now(ZoneInfo("America/Guayaquil")).month
accounts = [x.strip() for x in os.environ.get("ACCOUNTS", "noface-00").split(",") if x.strip()][:5]
if month == 12:
    days = min(int(os.environ.get("DAYS", 360)), 364)
    render.render(render.load_activity(accounts, days, a.demo), a.out, int(os.environ.get("MAX_LIGHTS", 400)))
else:
    import mountains
    mountains.render(render.load_activity(accounts, 364, a.demo), a.out)
