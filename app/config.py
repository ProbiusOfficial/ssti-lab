import os


class Config:
    RESET_TOKEN = os.environ.get("RESET_TOKEN", "")
    SSTI_MAX_OUTPUT_CHARS = int(os.environ.get("SSTI_MAX_OUTPUT_CHARS", "262144"))
    FLAG_PATH = os.environ.get("FLAG_PATH", "/flag")
