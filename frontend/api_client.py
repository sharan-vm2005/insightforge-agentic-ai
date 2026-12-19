import requests

from config.settings import settings


BASE_URL = (
    f"http://{settings.api_host}:"
    f"{settings.api_port}"
)

REQUEST_TIMEOUT = 300


class APIError(Exception):
    pass


def make_request(
    method: str,
    endpoint: str,
    timeout: int = REQUEST_TIMEOUT,
    **kwargs
):

    url = f"{BASE_URL}{endpoint}"

    try:

        response = requests.request(
            method=method,
            url=url,
            timeout=timeout,
            **kwargs
        )

        if not response.ok:

            try:
                detail = response.json().get(
                    "detail",
                    response.text
                )

            except ValueError:
                detail = response.text

            raise APIError(
                f"HTTP {response.status_code}: "
                f"{detail}"
            )

        return response.json()

    except requests.exceptions.Timeout as exc:

        raise APIError(
            "The request timed out. Research may "
            "still be running on the backend. "
            "Check report history before retrying."
        ) from exc

    except requests.exceptions.ConnectionError as exc:

        raise APIError(
            "Cannot connect to FastAPI. "
            "Make sure the backend is running "
            f"at {BASE_URL}"
        ) from exc

    except requests.exceptions.RequestException as exc:

        raise APIError(
            f"API request failed: {exc}"
        ) from exc


def get_health():

    return make_request(
        "GET",
        "/health",
        timeout=5
    )


def generate_research(
    query: str,
    uploaded_file=None
):

    if uploaded_file is not None:

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "text/csv"
            )
        }

        return make_request(
            "POST",
            "/research/upload",
            data={"query": query},
            files=files
        )

    return make_request(
        "POST",
        "/research",
        json={
            "query": query,
            "csv_data": None
        }
    )


def get_reports(
    limit: int = 50,
    offset: int = 0
):

    return make_request(
        "GET",
        "/reports",
        timeout=15,
        params={
            "limit": limit,
            "offset": offset
        }
    )


def get_report(report_id: str):

    return make_request(
        "GET",
        f"/reports/{report_id}",
        timeout=15
    )


def delete_report(report_id: str):

    return make_request(
        "DELETE",
        f"/reports/{report_id}",
        timeout=15
    )

def download_pdf(report_id: str) -> bytes:
    url = (
        f"{BASE_URL}/reports/"
        f"{report_id}/pdf"
    )
    try:
        response = requests.get(url,timeout=30)
        if not response.ok:
            raise APIError(
                f"PDF download failed: "
                f"HTTP {response.status_code}"
            )

        content_type = response.headers.get(
            "Content-Type",
            ""
        )

        if "application/pdf" not in content_type:
            raise APIError("Invalid PDF response")

        if not response.content.startswith(
            b"%PDF-"
        ):
            raise APIError("Invalid PDF file")

        return response.content

    except requests.exceptions.RequestException as exc:
        raise APIError(
            f"PDF download failed: {exc}"
        ) from exc