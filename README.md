# 🪙 Crypto portfolio on e-paper display

A small Python project that fetches **Kraken** portfolio and displays it on a **1.54" e-paper display** connected to a **Raspberry Pi 4**.

![Demo](./gif.gif)

## 📖 Instructions:

1. Store Kraken API credentials in a file with one key per line:
```
API_KEY
PRIVATE_KEY
```

2. Set up and run the project:
```sh
pipenv sync
export KRAKEN_CREDENTIALS=/path/to/credentials
pipenv run python3 main.py
```

## 🖥️ Display:

- Manufacturer: WeAct Studio
- Size: 1.54"
- Resolution: 200 x 200px
- Color: monochrome

## 🔌 Wiring:

| Color  | Signal             | RPi Pin        | GPIO Pin |
|--------|--------------------|---------------:|---------:|
| Red    | 3.3V VCC           | 1              | -        |
| Black  | GND                | 9              | -        |
| Yellow | SDA                | 19 (SPI0 MOSI) | 10       |
| Green  | SCL                | 23 (SPI0 SCLK) | 11       |
| Blue   | CS (chip select)   | 24 (SPI0 CS0)  | 8        |
| White  | D/C (data/command) | 22             | 25       |
| Orange | RES (reset?)       | 11             | 17       |
| Purple | BUSY (screen busy) | 18             | 24       |

## 🚨 Troubleshooting:

In case of `ModuleNotFoundError: No module named 'RPi'` error, create `.env` file with:

```sh
PYTHONPATH=$PYTHONPATH:/usr/lib/python3/dist-packages
```

## 📚 References:

- https://pypi.org/project/krakenex/
- https://docs.kraken.com/api/docs/guides/global-intro
- https://learn.adafruit.com/adafruit-1-54-eink-display-breakouts?view=all
- https://docs.circuitpython.org/projects/epd/en/latest/api.html

