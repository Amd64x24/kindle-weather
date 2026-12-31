import datetime as dt
import json
import os
import urllib.request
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
    1: "Glownie bezchmurnie",
    2: "Czesciowe zachmurzenie",
    3: "Pochmurno",
    45: "Mgla",
    48: "Szadz",
    51: "Slaba mzawka",
    61: "Slaby deszcz",
    63: "Deszcz",
    71: "Slaby snieg",
    73: "Snieg",
    80: "Przelotny deszcz",
    95: "Burza",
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

    now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M UTC")

    draw.text((36, 32), "KINDLE 4 WEATHER", font=f_hdr, fill=0)
    draw.line((36, 78, 564, 78), fill=0, width=3)

    draw.text((36, 130), f"{temp}°C", font=f_temp, fill=0)
    draw.text((40, 320), desc, font=f_desc, fill=0)

    draw.line((36, 395, 564, 395), fill=0, width=2)

    lines = [
        f"Odczuwalna: {feels}°C",
        f"Wilgotnosc:  {hum}%",
        f"Wiatr:       {wind} km/h",
        f"Cisnienie:   {press} hPa",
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
