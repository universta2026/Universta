"""Central settings for the Europe (top inbound-student countries) courses ETL pipeline."""
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = PIPELINE_DIR.parent
ENV_FILE = BACKEND_DIR.parent / ".env"                      # holds DATABASE_URL

OUTPUT_DIR = BACKEND_DIR / "Universities data"       # Excel output lives here
OUTPUT_XLSX = OUTPUT_DIR / "Europe_courses_ETL.xlsx"

DATA_DIR = PIPELINE_DIR / "data"
CHECKPOINT_DIR = DATA_DIR / "checkpoints"            # one JSON per batch (resume support)
RAW_DIR = DATA_DIR / "raw"                           # optional gzip'd HTML (--save-raw)

# --- scope -------------------------------------------------------------
CONTINENT = "Europe"                                 # value of universities.continent
# Top-5 European countries by inbound students (Project Atlas 2024), processed in this order = fewest universities first.
COUNTRY_ORDER = ["ES", "DE", "RU", "GB", "FR"]       # Spain 650, Germany 1012, Russia 1258, United Kingdom 1429, France 1590
BATCH_SIZE = 50
OVERRIDES_FILE = Path(__file__).resolve().parent / "data" / "website_overrides.json"

# --- crawler behaviour -------------------------------------------------
USER_AGENT = "UniverstaCourseETL/1.0 (research crawler; honours robots.txt)"
WORKERS = 8                       # universities crawled in parallel (different hosts)
REQUEST_DELAY_SECONDS = 1.0       # minimum gap between requests to the SAME host
MAX_CRAWL_DELAY_SECONDS = 10.0    # cap on a robots.txt Crawl-delay we are willing to honour
REQUEST_TIMEOUT_SECONDS = 15
MAX_PAGE_BYTES = 2_000_000
MAX_PAGES_PER_UNIVERSITY = 25
MAX_DEPTH = 2                     # homepage = depth 0
SITEMAP_CANDIDATES = 10           # max course-looking URLs taken from sitemaps
UNIVERSITY_TIME_BUDGET_SECONDS = 150
MAX_COURSES_PER_UNIVERSITY = 2000

# --- optional government / regulator listing pages ---------------------
# {"NZ": [{"name": "<source name>", "url": "<listing page>"}], ...}
# Left EMPTY on purpose: only add URLs you have checked yourself.  Courses found here are
# written to their own sheet ("Govt Source Courses") and are NOT attributed to a university.
GOVT_SOURCES: dict[str, list[dict]] = {}
