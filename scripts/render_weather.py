import datetime as dt
import json
import os
import urllib.request
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

LAT = os.getenv("WEATHER_LAT", "50.0989")
LON = os.getenv("WEATHER_LON", "19.2456")
TZ = os.getenv("WEATHER_TZ", "Europe/Warsaw")

URL = (
    f"https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    f"&current=temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,pressure_msl,weather_code"
    f"&timezone={TZ}"
)

W_CODES = {
    0: "Bezchmurnie",
    1: "Przeważnie bezchmurnie",
    2: "Częściowe zachmurzenie",
    3: "Pochmurno",
    45: "Mgła",
    48: "Mgła osadzająca szadź",
    51: "Lekka mżawka",
    53: "Umiarkowana mżawka",
    55: "Gęsta mżawka",
    56: "Lekka marznąca mżawka",
    57: "Gęsta marznąca mżawka",
    61: "Lekki deszcz",
    63: "Umiarkowany deszcz",
    65: "Silny deszcz",
    66: "Lekki marznący deszcz",
    67: "Silny marznący deszcz",
    71: "Lekki śnieg",
    73: "Umiarkowany śnieg",
    75: "Silny śnieg",
    77: "Ziarna śnieżne",
    80: "Lekkie przelotne opady",
    81: "Umiarkowane przelotne opady",
    82: "Silne przelotne opady",
    85: "Lekkie przelotne opady śniegu",
    86: "Silne przelotne opady śniegu",
    95: "Burza",
    96: "Burza z lekkim gradem",
    99: "Burza z silnym gradem",
}


def load_font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "kindle-weather/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cur = data.get("current", {})
    temp = cur.get("temperature_2m", "--")
    feels = cur.get("apparent_temperature", "--")
    hum = cur.get("relative_humidity_2m", "--")
    wind = cur.get("wind_speed_10m", "--")
    press = cur.get("pressure_msl", "--")
    code = cur.get("weather_code", -1)
    desc = W_CODES.get(code, f"Kod {code}")

    img = Image.new("L", (600, 800), color=255)
    draw = ImageDraw.Draw(img)

    f_hdr = load_font(28)
    f_temp = load_font(148)
    f_desc = load_font(36)
    f_meta = load_font(28)
    f_foot = load_font(22)

    tz_info = ZoneInfo(TZ)
    now_local = dt.datetime.now(tz_info)
    now_str = now_local.strftime("%Y-%m-%d %H:%M %Z")

    draw.text((36, 32), "KINDLE 4 WEATHER", font=f_hdr, fill=0)
    draw.line((36, 78, 564, 78), fill=0, width=3)

    draw.text((36, 130), f"{temp}°C", font=f_temp, fill=0)
    draw.text((40, 320), desc, font=f_desc, fill=0)

    draw.line((36, 395, 564, 395), fill=0, width=2)

    lines = [
        f"Odczuwalna: {feels}°C",
        f"Wilgotność:  {hum}%",
        f"Wiatr:       {wind} km/h",
        f"Ciśnienie:   {press} hPa",
    ]
    y = 435
    for line in lines:
        draw.text((40, y), line, font=f_meta, fill=0)
        y += 58

    draw.line((36, 715, 564, 715), fill=0, width=2)
    draw.text((36, 738), f"Aktualizacja: {now_str}", font=f_foot, fill=0)

    os.makedirs("out", exist_ok=True)
    out_path = "out/weather.png"
    img.save(out_path, format="PNG", optimize=True)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
