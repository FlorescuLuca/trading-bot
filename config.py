from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "storage" / "data"
ARTICLES_DB = DATA_DIR / "articles.db"
ENTITY_JSON = DATA_DIR / "company_tickers_exchange.json"
ALIAS_JSON = DATA_DIR / "company_aliases.json"

MODEL_NAME = "hf:magnitudedev/Muse-Glimmer-1.5-30B-GGUF/IQ2_XXS/Muse-Glimmer-1.5-30B-IQ2_XXS.gguf"
PROMPT_VERSION = 1.0

FEED_PARAMS = {
    "language": "en-US",
    "country": "US",
    "timeframe": "1h"
}

FEED_QUERIES = [
    "NVIDIA stock",
    "Microsoft stock",
    "Apple stock",
    "Amazon stock",
    "Google stock OR Alphabet stock",
    "Meta stock",
    "Tesla stock",
    "AMD stock",
    "Intel stock",
    "Broadcom stock",
    "Palantir stock",
    "Netflix stock",
    "JPMorgan stock",
    "Goldman Sachs stock",
    "Berkshire Hathaway stock",
    "Walmart stock",
    "Eli Lilly stock",
    "Novo Nordisk stock",
    "ASML stock",
    "TSMC stock",
]

FAILURE_MESSAGES = [
    "javascript disabled",
    "enable javascript",
    "enable js",
    "please enable js",
    "supports javascript",
    "disable any ad blocker",
    "ad blocker",
    "access denied",
    "unable to allow access",
    "unable to access this page",
    "checking your browser",
    "automated requests",
    "protect against malicious bots",
    "confirm you are human",
    "the action you just performed"
]

MIN_CONTENT_WORDS = 80
MAX_CONTENT_WORDS = 3000
TIMESTAMP_LINE_PATTERN = r"(?m)^\s*[-–—]?\s*\d{1,2}:\d{2}\s*$"

REQUEST_TIMEOUT_SECONDS = 10
REQUEST_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

PLAYWRIGHT_HEADLESS = True
PLAYWRIGHT_JAVASCRIPT_ENABLED = True
PLAYWRIGHT_WAIT_UNTIL = "domcontentloaded"
PLAYWRIGHT_NAVIGATION_TIMEOUT_MS = 20000
PLAYWRIGHT_POST_NAVIGATION_WAIT_MS = 5000
