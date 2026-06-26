import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", encoding="utf-8-sig")

SENSO_API_KEY = os.environ["SENSO_API_KEY"]
TAVILY_API_KEY = os.environ["TAVILY_API_KEY"]
PMTX_TOKEN = os.environ["PMTX_TOKEN"]
PROMETHEUX_PROJECT_ID = os.environ.get("PROMETHEUX_PROJECT_ID", "261e793f6cb")
JARVISPY_URL = os.environ.get(
    "JARVISPY_URL", "https://api.prometheux.ai/jarvispy/solo/manablumicz"
)
SENSO_BASE = "https://apiv2.senso.ai/api/v1"
CSV_PATH = ROOT / "data" / "ergenverse_entities_2.csv"
CSV_PATH_LEGACY = ROOT / "data" / "ergenverse_entities.csv"
PROMETHEUX_CSV_NAME = "ergenverse_entities_2.csv"
ENCOUNTERS_CSV_PATH = ROOT / "data" / "ergenverse_encounters.csv"
DEMO_CACHE_PATH = ROOT / "data" / "demo_cache.json"
ERGENVERSE_FOLDER_ID = "12e8b605-06c1-4a5b-9287-0e9eaeb1b047"
SENSO_MAX_RESULTS = 15
API_TIMEOUT_SEC = 45

# Tavily extract works on these; Toutiao/Zhihu/Tieba use search snippets instead.
EXTRACT_URLS = [
    "https://vsbattles.fandom.com/wiki/Ergenverse",
    "https://vsbattles.fandom.com/wiki/Cultivation_(Er_Gen)",
    "https://www.bilibili.com/read/cv9418987",
    "https://www.163.com/dy/article/GN2K0DHL0552LJTF.html",
    "https://www.chinawriter.com.cn/n1/2022/1027/c404027-32552932.html",
    "https://baike.baidu.com/item/%E4%B8%80%E5%BF%B5%E6%B0%B8%E6%81%92/19615722",
]

SOURCE_URLS = [
    "https://www.toutiao.com/article/7614482931377111579/",
    *EXTRACT_URLS,
]
