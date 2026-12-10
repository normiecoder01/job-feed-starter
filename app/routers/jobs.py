"""Jobs route handler."""
from fastapi import APIRouter, Query, Request

from app.exceptions import InvalidFilterError
from app.schemas import ErrorOut, JobOut
from jobfeed.feed import search

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get(
    "",
    response_model=list[JobOut],
    responses={
        400: {"model": ErrorOut, "description": "Invalid filter parameter"},
        422: {"model": ErrorOut, "description": "Validation error"},
        503: {"model": ErrorOut, "description": "Job data source unavailable"},
    },
)
def get_jobs(
    request: Request,
    city: str | None = Query(
        default=None,
        min_length=1,
        max_length=100,
        description="Filter by city name (aliases and case ignored)",
    ),
    q: str | None = Query(
        default=None,
        min_length=1,
        max_length=100,
        description="Case-insensitive substring match against job title",
    ),
    fresher_only: bool = Query(
        default=False,
        description="Only include fresher-friendly jobs (0-1 years experience)",
    ),
    fuzzy: bool = Query(
        default=True,
        description="Enable typo-tolerant fuzzy matching for role search",
    ),
):
    if city is not None and not city.strip():
        raise InvalidFilterError("Query parameter 'city' must not be blank.")
    if q is not None and not q.strip():
        raise InvalidFilterError("Query parameter 'q' must not be blank.")

    jobs = request.app.state.repo.get_all()
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only, fuzzy=fuzzy)
