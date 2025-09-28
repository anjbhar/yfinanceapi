import os
import sys
from fastapi.testclient import TestClient

# Add the project root to the system path to allow for module imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services import fetcher

client = TestClient(app)

def test_health_check():
    """Tests the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_read_root():
    """Tests the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Finance API. Go to /docs for documentation."}

def test_get_stock_data_success():
    """Tests the /stock/{ticker} endpoint with a valid ticker."""
    response = client.get("/stock/AAPL")
    assert response.status_code == 200
    assert "regularMarketPrice" in response.json()

def test_get_stock_data_not_found():
    """Tests the /stock/{ticker} endpoint with an invalid ticker."""
    response = client.get("/stock/INVALIDTICKERXYZ")
    assert response.status_code == 404
    assert response.json() == {"detail": "Data not found for the specified ticker."}

def test_get_timeseries_data_success():
    """Tests the /timeseries endpoint with valid parameters."""
    response = client.get("/timeseries?tickers=AAPL GOOG")
    assert response.status_code == 200
    response_json = response.json()
    assert "timeseries" in response_json
    assert isinstance(response_json["timeseries"], list)

def test_get_stock_history_data_success():
    """Tests the /history/{ticker} endpoint with a valid ticker."""
    response = client.get("/history/MSFT")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_stock_news_data_success():
    """Tests the /news/{ticker} endpoint with a valid ticker."""
    response = client.get("/news/TSLA")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_analyst_recommendations_data_success():
    """Tests the /recommendations/{ticker} endpoint with a valid ticker."""
    response = client.get("/recommendations/AMZN")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
