"""Decoupled job data repository interface and JSON implementation."""
import json
import logging
from pathlib import Path
from typing import Protocol

from app.exceptions import DataSourceError

logger = logging.getLogger(__name__)


class JobRepository(Protocol):
    """Abstraction over job storage so JSON can be swapped for a database later."""

    def get_all(self) -> list[dict]:
        ...


class JsonJobRepository:
    """Loads job postings from a JSON file and raises DataSourceError on failure."""

    def __init__(self, path: Path | str):
        self._path = Path(path)

    def get_all(self) -> list[dict]:
        try:
            with self._path.open(encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            logger.exception("Failed to load jobs from %s", self._path)
            raise DataSourceError("Unable to load job data.") from exc

        if not isinstance(data, list):
            logger.error("Expected a JSON list in %s, got %s", self._path, type(data).__name__)
            raise DataSourceError("Invalid job data format.")

        return data
