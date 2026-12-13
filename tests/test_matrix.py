import asyncio
import httpx
import pytest

from main import MatrixFetchError, MatrixParseError, get_matrix, parse_matrix, traverse_spiral

SOURCE_URL = "https://raw.githubusercontent.com/avito-tech/python-trainee-assignment/main/matrix.txt"
TRAVERSAL = [
    10, 50, 90, 130,
    140, 150, 160, 120,
    80, 40, 30, 20,
    60, 100, 110, 70,
]


def test_get_matrix_avito():
    assert asyncio.run(get_matrix(SOURCE_URL)) == TRAVERSAL


def test_parse_matrix():
    raw = """
    +----+----+
    |  1 |  2 |
    +----+----+
    |  3 |  4 |
    +----+----+
    """
    assert parse_matrix(raw) == [[1, 2], [3, 4]]


def test_traverse_1x1():
    assert traverse_spiral([[42]]) == [42]


def test_traverse_3x3():
    matrix = [
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
    ]
    assert traverse_spiral(matrix) == [1, 4, 7, 8, 9, 6, 3, 2, 5]


@pytest.mark.asyncio
async def test_server_error(monkeypatch):
    async def mock_get(self, url):
        request = httpx.Request("GET", url)
        response = httpx.Response(500, request=request)
        raise httpx.HTTPStatusError("Server error", request=request, response=response)

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)
    with pytest.raises(MatrixFetchError):
        await get_matrix("https://example.com/matrix.txt")


@pytest.mark.asyncio
async def test_timeout_error(monkeypatch):
    async def mock_get(self, url):
        raise httpx.TimeoutException("Request timed out")

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)
    with pytest.raises(MatrixFetchError):
        await get_matrix("https://example.com/matrix.txt")


@pytest.mark.asyncio
async def test_invalid_url():
    with pytest.raises(ValueError):
        await get_matrix("not-a-valid-url")


def test_empty_matrix():
    with pytest.raises(MatrixParseError):
        parse_matrix("")


def test_non_square_matrix():
    raw = """
    +---+---+---+
    | 1 | 2 | 3 |
    +---+---+---+
    | 4 | 5 | 6 |
    +---+---+---+
    """
    with pytest.raises(MatrixParseError):
        parse_matrix(raw)


def test_invalid_cell_value():
    raw = """
    +----+----+
    | 1  | -2 |
    +----+----+
    | 3  | 4  |
    +----+----+
    """
    with pytest.raises(MatrixParseError):
        parse_matrix(raw)