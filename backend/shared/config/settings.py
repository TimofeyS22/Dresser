from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://dresser:dresser@localhost:5432/dresser"
    REDIS_URL: str = "redis://localhost:6379/0"

    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    REFRESH_TOKEN_ROTATION_ENABLED: bool = True
    REFRESH_TOKEN_BLACKLIST_PREFIX: str = "dresser:auth:refresh:blacklist"
    REFRESH_TOKEN_REVOKE_BEFORE_PREFIX: str = "dresser:auth:refresh:revoke_before"

    WEATHER_API_KEY: str = ""

    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333

    EMBEDDING_MODEL: str = "Marqo/marqo-fashionSigLIP"
    EMBEDDING_DIM: int = 768
    EMBEDDING_GATEWAY_URL: str = "http://localhost:8010"

    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET: str = "dresser"

    GIGACHAT_API_KEY: str = ""
    GIGACHAT_API_URL: str = "https://gigachat.devices.sberbank.ru/api/v1"

    # Provider-agnostic AI settings (OpenAI-compatible APIs).
    # Can point to GigaChat, vLLM, Ollama (OpenAI bridge), LocalAI, etc.
    AI_PROVIDER: str = "gigachat"
    AI_API_KEY: str = ""
    AI_API_URL: str = ""
    AI_MODEL: str = "GigaChat"
    AI_GATEWAY_ENABLED: bool = False
    AI_GATEWAY_MODEL: str = "qwen2.5:7b"

    # Model routing tiers.
    AI_TIER_CHEAP_MODEL: str = "mistral-7b-instruct"
    AI_TIER_DEFAULT_MODEL: str = "qwen2.5-7b-instruct"
    AI_TIER_HIGH_QUALITY_MODEL: str = "llama-3.1-8b-instruct"

    VISION_API_KEY: str = ""
    VISION_API_URL: str = ""
    VISION_MODEL: str = "Qwen/Qwen2.5-VL-7B-Instruct"
    AI_ROUTING_DEFAULT_TIER: str = "default"
    AI_TASK_OUTFIT_TIER: str = "high_quality"
    AI_TASK_STYLIST_CHAT_TIER: str = "default"
    AI_PROMPT_OUTFIT_VERSION: str = "v3"
    AI_PROMPT_STYLIST_CHAT_VERSION: str = "v3"
    EMBEDDING_DRIFT_DEFAULT_SAMPLE_LIMIT: int = 400
    EMBEDDING_DRIFT_BASELINE_DAYS: int = 14
    EMBEDDING_DRIFT_MIN_SAMPLE_SIZE: int = 100
    EMBEDDING_DRIFT_MAX_MEAN_NORM_DELTA_PCT: float = 0.15
    EMBEDDING_DRIFT_MAX_STD_NORM_DELTA_PCT: float = 0.25
    EMBEDDING_DRIFT_MAX_MEAN_ABS_DELTA_PCT: float = 0.2

    # Vector collections (kept configurable to avoid hardcoded names).
    QDRANT_PRODUCT_COLLECTION: str = "product_embeddings"
    QDRANT_OUTFIT_COLLECTION: str = "outfit_embeddings"

    # Optional protection for mutating ingestion/admin endpoints.
    INGESTION_ADMIN_TOKEN: str = ""
    INGESTION_ADMIN_RATE_LIMIT_PER_MIN: int = 60
    INGESTION_ENABLED_MARKETPLACES: str = "befree,zarina,lime,gloria_jeans,12storeez,oodji,mango,sela"

    # Global API rate limiting (Redis token-bucket).
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_BUCKET_CAPACITY: int = 120
    RATE_LIMIT_REFILL_TOKENS_PER_SEC: float = 2.0
    RATE_LIMIT_REDIS_PREFIX: str = "dresser:ratelimit"
    RATE_LIMIT_EXCLUDE_PATHS: str = "/health,/health/ready,/metrics,/docs,/openapi.json,/redoc"
    RATE_LIMIT_TIER_DEFAULT_CAPACITY: int = 120
    RATE_LIMIT_TIER_DEFAULT_REFILL: float = 2.0
    RATE_LIMIT_TIER_AUTH_CAPACITY: int = 40
    RATE_LIMIT_TIER_AUTH_REFILL: float = 0.8
    RATE_LIMIT_TIER_SEARCH_CAPACITY: int = 90
    RATE_LIMIT_TIER_SEARCH_REFILL: float = 1.5
    RATE_LIMIT_TIER_AI_CAPACITY: int = 30
    RATE_LIMIT_TIER_AI_REFILL: float = 0.5
    RATE_LIMIT_TIER_INGESTION_CAPACITY: int = 20
    RATE_LIMIT_TIER_INGESTION_REFILL: float = 0.33
    RATE_LIMIT_PATH_TIERS: str = (
        "/api/v1/auth/=auth,/api/v1/marketplace/=search,/api/v1/ai/=ai,/api/v1/ingestion/=ingestion"
    )

    TRUSTED_PROXY_CIDRS: str = "127.0.0.1/32,::1/128"
    REAL_IP_HEADER: str = "x-forwarded-for"
    ABUSE_BLOCKED_UA_SUBSTRINGS: str = "sqlmap,nikto,nmap,masscan,acunetix,zgrab"
    ABUSE_BLOCK_PATH_PATTERNS: str = "../,..\\,%2e%2e,%2e%2f,<script,%3cscript"
    ALLOWED_HOSTS: str = "localhost,127.0.0.1,test"
    PII_RETENTION_DAYS: int = 365
    ANALYTICS_RETENTION_DAYS: int = 180
    COMPLIANCE_ADMIN_TOKEN: str = ""

    # Sentry error monitoring (optional).
    SENTRY_DSN: str = ""
    SENTRY_ENVIRONMENT: str = "local"
    SENTRY_TRACES_SAMPLE_RATE: float = 0.0

    # Optional secret file paths (Docker/K8s secrets style).
    DATABASE_URL_FILE: str = ""
    REDIS_URL_FILE: str = ""
    JWT_SECRET_FILE: str = ""
    AI_API_KEY_FILE: str = ""
    GIGACHAT_API_KEY_FILE: str = ""
    S3_SECRET_KEY_FILE: str = ""
    INGESTION_ADMIN_TOKEN_FILE: str = ""
    SENTRY_DSN_FILE: str = ""

    # Virtual try-on service.
    TRYON_API_URL: str = ""
    TRYON_API_KEY: str = ""

    # YooKassa payment settings.
    YOOKASSA_SHOP_ID: str = ""
    YOOKASSA_SECRET_KEY: str = ""
    YOOKASSA_RETURN_URL: str = "https://drssr.ru/payment/success"
    SUBSCRIPTION_PRICE_PREMIUM: float = 449.0
    SUBSCRIPTION_PRICE_PRO: float = 899.0
    SUBSCRIPTION_TRIAL_DAYS: int = 7

    # Affiliate programme tags (append to marketplace deep_links for revenue).
    AFFILIATE_WB_TAG: str = ""
    AFFILIATE_OZON_TAG: str = ""
    AFFILIATE_LAMODA_TAG: str = ""

    # Scraper networking / anti-bot controls.
    SCRAPER_PROXY_URL: str = ""
    SCRAPER_TIMEOUT_SECONDS: float = 30.0
    SCRAPER_VERIFY_TLS: bool = True
    WB_INGESTION_CATEGORIES: str = "women_dress,women_blouse,women_jeans,women_skirt,women_coat"
    WB_INGESTION_MAX_PRODUCTS: int = 120
    WB_INGESTION_PROFILE: str = "dev"
    WB_INGESTION_CRON_MINUTE: str = "0"
    WB_INGESTION_CRON_HOUR: str = "*/2"
    WB_QUALITY_MIN_ATTRIBUTE_COMPLETENESS: float = 0.45
    WB_DAYTIME_CATEGORIES: str = "women_dress,women_blouse,women_jeans"
    WB_DAYTIME_MAX_PRODUCTS: int = 40
    WB_DAYTIME_PROFILE: str = "dev"
    WB_DAYTIME_QUALITY_THRESHOLD: float = 0.7
    WB_DAYTIME_CRON_MINUTE: str = "15"
    WB_DAYTIME_CRON_HOUR: str = "*/1"
    WB_CONSECUTIVE_BLOCKED_CATEGORIES_STOP: int = 2
    WB_NIGHT_CATEGORIES: str = "women_dress,women_blouse,women_jeans,women_skirt,women_coat"
    WB_NIGHT_MAX_PRODUCTS: int = 180
    WB_NIGHT_PROFILE: str = "stage"
    WB_NIGHT_QUALITY_THRESHOLD: float = 0.72
    WB_NIGHT_CRON_MINUTE: str = "30"
    WB_NIGHT_CRON_HOUR: str = "3"
    WB_NIGHT_ORCHESTRATOR_ENABLED: bool = True
    WB_NIGHT_ORCHESTRATOR_CRON_MINUTE: str = "40"
    WB_NIGHT_ORCHESTRATOR_CRON_HOUR: str = "3"
    WB_NIGHT_ORCHESTRATOR_SLA_MINUTES: int = 120
    WB_POSTRUN_MIN_NEW_OBJECTS: int = 80
    WB_POSTRUN_MIN_ATTRIBUTE_COMPLETENESS: float = 0.15
    WB_POSTRUN_DATASET_DAYS: int = 45
    WB_POSTRUN_DATASET_OUTPUT_DIR: str = "/app/artifacts/training_wb_nightly"
    WB_POSTRUN_DRIFT_COLLECTION: str = "product"
    WB_POSTRUN_DRIFT_SAMPLE_LIMIT: int = 500
    WB_POSTRUN_RANKING_DAYS: int = 45
    WB_POSTRUN_RANKING_LIMIT: int = 100
    WB_POSTRUN_RANKING_OUTPUT_DIR: str = "/app/artifacts/training_wb_nightly"
    WB_NIGHT_REPORTS_DIR: str = "/app/artifacts/night_runs"
    WB_NIGHT_REPORTS_KEEP: int = 30
    OUTFIT_KNOWLEDGE_ENABLED: bool = True
    OUTFIT_KNOWLEDGE_CURATED_FILE: str = "data/outfit_knowledge_curated.json"
    OUTFIT_KNOWLEDGE_PINTEREST_LOOKBACK_DAYS: int = 30
    OUTFIT_KNOWLEDGE_MAX_PINTEREST_SAMPLES: int = 3000
    OUTFIT_KNOWLEDGE_IMPORT_BATCH_SIZE: int = 500
    OUTFIT_KNOWLEDGE_NIGHT_CRON_MINUTE: str = "50"
    OUTFIT_KNOWLEDGE_NIGHT_CRON_HOUR: str = "3"
    OUTFIT_KNOWLEDGE_MIN_QUALITY_SCORE: float = 0.45
    SHADOWSOCKS_SERVER: str = ""
    SHADOWSOCKS_SERVER_PORT: int = 443
    SHADOWSOCKS_PASSWORD: str = ""
    SHADOWSOCKS_METHOD: str = "chacha20-ietf-poly1305"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    def model_post_init(self, __context) -> None:
        self.DATABASE_URL = _resolve_secret(self.DATABASE_URL, self.DATABASE_URL_FILE)
        self.REDIS_URL = _resolve_secret(self.REDIS_URL, self.REDIS_URL_FILE)
        self.JWT_SECRET = _resolve_secret(self.JWT_SECRET, self.JWT_SECRET_FILE)
        self.AI_API_KEY = _resolve_secret(self.AI_API_KEY, self.AI_API_KEY_FILE)
        self.GIGACHAT_API_KEY = _resolve_secret(self.GIGACHAT_API_KEY, self.GIGACHAT_API_KEY_FILE)
        self.S3_SECRET_KEY = _resolve_secret(self.S3_SECRET_KEY, self.S3_SECRET_KEY_FILE)
        self.INGESTION_ADMIN_TOKEN = _resolve_secret(
            self.INGESTION_ADMIN_TOKEN, self.INGESTION_ADMIN_TOKEN_FILE
        )
        self.SENTRY_DSN = _resolve_secret(self.SENTRY_DSN, self.SENTRY_DSN_FILE)


def _resolve_secret(current_value: str, file_path: str) -> str:
    if file_path and file_path.strip():
        try:
            with open(file_path.strip(), encoding="utf-8") as f:
                value = f.read().strip()
                if value:
                    return value
        except OSError:
            # Keep current env value if secret file is unavailable.
            return current_value
    return current_value


settings = Settings()
