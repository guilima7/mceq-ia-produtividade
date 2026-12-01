from pathlib import Path
from urllib.request import urlretrieve

URL = "https://raw.githubusercontent.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/7ff2d76/data_complete.csv"
DEST = Path(__file__).resolve().parent / "dados" / "brutos" / "data_complete.csv"
DEST.parent.mkdir(parents=True, exist_ok=True)

print(f"Baixando {URL}")
urlretrieve(URL, DEST)
print(f"Salvo em {DEST}")
