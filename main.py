from urllib.parse import urlparse
import httpx
import os

class MatrixFetchError(Exception):
    pass

class MatrixParseError(ValueError):
    pass

def validate_url(url: str) -> None:
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("URL must be a valid HTTP or HTTPS address")

def get_timeout() -> float:
    raw = os.getenv("MATRIX_TIMEOUT", "10.0")
    try:
        timeout = float(raw)
        if timeout <= 0:
            raise ValueError
        return timeout
    except ValueError as error:
        raise ValueError("MATRIX_TIMEOUT must be a positive number") from error


async def fetch_matrix_text(url: str) -> str:
    validate_url(url)
    timeout = get_timeout()
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text
    except httpx.HTTPError as error:
        raise MatrixFetchError(f"Failed to fetch matrix: {error}") from error

def parse_matrix(text: str) -> list[list[int]]:
    matrix: list[list[int]] = []
    for line in text.splitlines():
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("+"):
            continue
        if not (cleaned.startswith("|") and cleaned.endswith("|")):
            raise MatrixParseError("Invalid matrix row format")
        cells = [item.strip() for item in cleaned.strip("|").split("|")]
        row: list[int] = []
        for item in cells:
            if not item.isdigit():
                raise MatrixParseError(f"Invalid matrix value: {item!r}")
            row.append(int(item))
        if row:
            matrix.append(row)

    if not matrix:
        raise MatrixParseError("Matrix is empty")

    size = len(matrix)
    if any(len(row) != size for row in matrix):
        raise MatrixParseError("Matrix must be square")

    return matrix

def traverse_spiral(matrix: list[list[int]]) -> list[int]:
    if not matrix:
        return []

    result: list[int] = []
    top = 0
    bottom = len(matrix) - 1
    left = 0
    right = len(matrix[0]) - 1

    while top <= bottom and left <= right:
        for row in range(top, bottom + 1):
            result.append(matrix[row][left])
        left += 1

        if top <= bottom:
            for col in range(left, right + 1):
                result.append(matrix[bottom][col])
            bottom -= 1

        if left <= right:
            for row in range(bottom, top - 1, -1):
                result.append(matrix[row][right])
            right -= 1

        if top <= bottom:
            for col in range(right, left - 1, -1):
                result.append(matrix[top][col])
            top += 1

    return result

async def get_matrix(url: str) -> list[int]:
    text = await fetch_matrix_text(url)
    matrix = parse_matrix(text)
    return traverse_spiral(matrix)