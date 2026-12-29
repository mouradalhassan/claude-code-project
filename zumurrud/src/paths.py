from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FONTS, SOURCES, BUILD = ROOT/"fonts", ROOT/"src/sources", ROOT/"src/build"
BUILD.mkdir(exist_ok=True)
