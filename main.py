import httpx

class MatrixFetchError(Exception):
    pass

async def fetch_matrix_text(url: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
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
        cells = [item.strip() for item in cleaned.strip("|").split("|")]
        row = [int(item) for item in cells if item]
        if row:
            matrix.append(row)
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