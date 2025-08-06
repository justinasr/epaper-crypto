import logging
import os
from datetime import datetime

import board
import busio
# Display
import digitalio
from adafruit_epd.epd import Adafruit_EPD
from adafruit_epd.ssd1681 import Adafruit_SSD1681
from PIL import Image, ImageDraw, ImageFont

# Kraken
from kraken import API

# Logging
log_format = "[%(asctime)s][%(levelname)s] %(message)s"
logging.basicConfig(format=log_format, level=logging.INFO)
logger = logging.getLogger(__name__)


# Display
def get_display() -> Adafruit_SSD1681:
    spi = busio.SPI(board.SCK, MOSI=board.MOSI, MISO=board.MISO)
    ecs = digitalio.DigitalInOut(board.CE0)
    dc = digitalio.DigitalInOut(board.D25)
    rst = digitalio.DigitalInOut(board.D17)
    busy = digitalio.DigitalInOut(board.D24)
    srcs = None
    display = Adafruit_SSD1681(
        width=200,
        height=200,
        spi=spi,
        cs_pin=ecs,
        dc_pin=dc,
        sramcs_pin=srcs,
        rst_pin=rst,
        busy_pin=busy,
    )
    display.rotation = 1
    display.fill(Adafruit_EPD.WHITE)
    return display


# Kraken
def get_crypto() -> dict:
    pair = "XETHZEUR"
    api = API()
    api.load_key(os.getenv("KRAKEN_CREDENTIALS"))
    account_balance = api.query_private("Balance")
    if account_balance.get("error"):
        err = account_balance.get("error")
        logger.error("ERROR: cannot get balance %s", err)
        exit(1)

    crypto_price = api.query_public("Ticker", {"pair": pair})
    if crypto_price.get("error"):
        err = crypto_price.get("error")
        logger.error("ERROR: cannot get ticker %s", err)
        exit(1)

    account_balance = account_balance.get("result")
    crypto_price = crypto_price.get("result", {}).get(pair)
    eth_price = float(crypto_price["a"][0])
    eth_low = float(crypto_price["l"][1])
    eth_high = float(crypto_price["h"][1])
    eth = float(account_balance.get("XETH", 0)) + float(account_balance.get("ETH.F", 0))
    eur = float(account_balance.get("ZEUR", 0))
    staked_eur = float(account_balance.get("EUR.M", 0))
    staked_eth = float(account_balance.get("ETH2.S", 0))
    total = eth_price * (eth + staked_eth) + eur + staked_eur

    return {
        "eth_price": eth_price,
        "eth_low": eth_low,
        "eth_high": eth_high,
        "eth": eth,
        "eur": eur,
        "total": total,
        "staked_eur": staked_eur,
        "staked_eth": staked_eth,
    }


def main():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    display = get_display()
    crypto = get_crypto()

    # Get drawing object to draw on image
    image = Image.new("RGB", (display.width, display.height))
    draw = ImageDraw.Draw(image)
    # Define colors
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    # Draw a filled box as the background
    draw.rectangle((0, 0, display.width - 1, display.height - 1), fill=WHITE)

    # Load a TTF Font
    font_big = ImageFont.truetype("BebasNeue-Regular.ttf", 52)
    font_half_big = ImageFont.truetype("BebasNeue-Regular.ttf", 24)
    font_medium = ImageFont.truetype("BebasNeue-Regular.ttf", 28)
    font_small = ImageFont.truetype("BebasNeue-Regular.ttf", 20)
    # Draw price
    text1 = f"{crypto['eth_price']:.2f}"
    text2 = "€/ETH"
    (text1_width, text1_height) = font_big.getsize(text1)
    (text2_width, text2_height) = font_half_big.getsize(text2)
    text_width = text1_width + text2_width
    y = -5
    draw.text(
        (display.width // 2 - text_width // 2, y),
        text1,
        font=font_big,
        fill=BLACK,
    )
    draw.text(
        (
            display.width // 2 - text_width // 2 + text1_width,
            y + text1_height - text2_height,
        ),
        text2,
        font=font_half_big,
        fill=BLACK,
    )
    y = text1_height - 5

    # Draw 24h low and high
    text1 = f"L:{crypto['eth_low']:.2f} | H:{crypto['eth_high']:.2f}"
    (text1_width, text1_height) = font_small.getsize(text1)
    draw.text(
        (display.width // 2 - text1_width // 2, y),
        text1,
        font=font_small,
        fill=BLACK,
    )
    y += text1_height - 8

    # Draw EUR balance
    if crypto["eur"] >= 0.01:
        text1 = "EUR"
        text2 = f"{crypto['eur']:.2f}".rstrip("0").rstrip(".")
        (text2_width, text2_height) = font_medium.getsize(text2)
        draw.text((0, y), text1, font=font_medium, fill=BLACK)
        draw.text((display.width - text2_width, y), text2, font=font_medium, fill=BLACK)
        y += text2_height

    # Draw staked balance
    if crypto["staked_eur"] >= 0.01:
        text1 = "STAKED EUR"
        text2 = f"{crypto['staked_eur']:.2f}".rstrip("0").rstrip(".")
        (text2_width, text2_height) = font_medium.getsize(text2)
        draw.text((0, y), text1, font=font_medium, fill=BLACK)
        draw.text((display.width - text2_width, y), text2, font=font_medium, fill=BLACK)
        y += text2_height

    # Draw ETH balance
    if crypto["eth"] >= 0.0001:
        text1 = "ETH"
        text2 = f"{crypto['eth']:.4f}".rstrip("0").rstrip(".")
        (text2_width, text2_height) = font_medium.getsize(text2)
        draw.text((0, y), text1, font=font_medium, fill=BLACK)
        draw.text((display.width - text2_width, y), text2, font=font_medium, fill=BLACK)
        y += text2_height

    # Draw staked ETH balance
    if crypto["staked_eth"] >= 0.0001:
        text1 = "STAKED ETH"
        text2 = f"{crypto['staked_eth']:.4f}".rstrip("0").rstrip(".")
        (text2_width, text2_height) = font_medium.getsize(text2)
        draw.text((0, y), text1, font=font_medium, fill=BLACK)
        draw.text((display.width - text2_width, y), text2, font=font_medium, fill=BLACK)
        y += text2_height

    # Draw portfolio value
    text1 = "Portfolio"
    text2 = f"{crypto['total']:.2f}"
    (text2_width, text2_height) = font_medium.getsize(text2)
    draw.text((0, y), text1, font=font_medium, fill=BLACK)
    draw.text((display.width - text2_width, y), text2, font=font_medium, fill=BLACK)
    y += text2_height

    # Display image
    display.image(image)
    # Draw updated at value
    display.text(f"{now}", 0, display.height - 8, Adafruit_EPD.BLACK, size=1)
    display.display()


if __name__ == "__main__":
    main()
