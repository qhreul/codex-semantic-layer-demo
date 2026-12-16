"""Connection settings for the local, isolated demo databases."""
import os

import psycopg

from dotenv import load_dotenv
load_dotenv()

ARMS = ("bare", "grounded-en", "grounded-es")


def connect(arm):
    if arm not in ARMS:
        raise ValueError(f"Unknown demo arm: {arm}")
    account = "travel_" + arm.replace("-", "_")
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DATABASE"), user=os.getenv("POSTGRES_USER"), password=os.getenv("POSTGRES_PASSWORD"),
        connect_timeout=5,
    )
