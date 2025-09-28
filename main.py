from fastapi import FastAPI, HTTPException, Query, Response, Header, Depends, APIRouter
from typing import List, Optional, Dict, Any
import uvicorn
from services import fetcher
from io import StringIO
import csv

app = FastAPI(
    title="yFinance API",
    description="A simple API to fetch market data.",
    version="1.0.0"
)

def list_of_dicts_to_csv_string(data: List[Dict[str, Any]]) -> str:
    if not data:
        return ""
    
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    writer.writerows(data)
    
    return output.getvalue()

# --- Security ---

router = APIRouter()

@router.get("/stock/{ticker}", summary="Get current stock data")
def get_stock_data(
    ticker: str,
):
    """
    Fetches the latest data for a given stock ticker.
    """
    data = fetcher.get_stock_price(ticker)
    if not data:
        raise HTTPException(status_code=404, detail="Data not found for the specified ticker.")
    return data

@router.get("/timeseries", summary="Get historical time series data")
def get_timeseries_data(
    tickers: str = Query(..., description="One or more ticker symbols, separated by spaces (e.g., 'AAPL GOOG MSFT')."),
    period: str = Query("1mo", description="The time period for the data (e.g., '1d', '1mo', '1y'). See yfinance docs for valid periods."),
    interval: str = Query("1d", description="The data interval (e.g., '1m', '30m', '1d'). See yfinance docs for valid intervals."),
    start: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format. If provided, 'period' is ignored."),
    end: Optional[str] = Query(None, description="End date in YYYY-MM-DD format."),
    prepost: bool = Query(True, description="Include pre and post market data."),
):
    """
    Downloads historical OHLCV (Open, High, Low, Close, Volume) data for one or more tickers.
    """
    data = fetcher.download_timeseries_data(
        tickers=tickers,
        period=period,
        interval=interval,
        start=start,
        end=end,
        prepost=prepost,
    )
    
    if not data:
        raise HTTPException(
            status_code=404,
            detail="Could not download data for the specified ticker(s)."
        )

    return data


@router.get("/history/{ticker}", summary="Get stock history with dividends and splits")
def get_stock_history_data(
    ticker: str,
    period: str = Query("1mo", description="The time period for the data (e.g., '1d', '1mo', 'max')."),
    interval: str = Query("1d", description="The data interval (e.g., '1m', '30m', '1d')."),
    start: Optional[str] = Query(None, description="Start date in YYYY-MM-DD format. Overrides 'period'."),
    end: Optional[str] = Query(None, description="End date in YYYY-MM-DD format."),
    prepost: bool = Query(True, description="Include pre and post market data."),
):
    """
    Downloads historical data for a single ticker, including OHLCV, dividends, and stock splits.
    """
    data = fetcher.get_stock_history(
        ticker=ticker,
        period=period,
        interval=interval,
        start=start,
        end=end,
        prepost=prepost,
    )
    
    if not data:
        raise HTTPException(
            status_code=404,
            detail="Could not download history for the specified ticker."
        )

    return data


@router.get("/news/{ticker}", summary="Get recent news for a ticker")
def get_stock_news_data(ticker: str):
    """
    Fetches recent news articles for a single ticker.
    """
    data = fetcher.get_stock_news(ticker=ticker)
    if not data:
        raise HTTPException(status_code=404, detail="Could not find news for the specified ticker.")
    return data


@router.get("/recommendations/{ticker}", summary="Get analyst recommendations for a ticker")
def get_analyst_recommendations_data(ticker: str):
    """
    Fetches analyst recommendations for a single ticker.
    """
    data = fetcher.get_analyst_recommendations(ticker=ticker)
    if not data:
        raise HTTPException(status_code=404, detail="Could not find recommendations for the specified ticker.")
    return data

# --- Public Endpoints ---

@app.get("/health", summary="Health Check")
def health_check():
    """
    Simple health check endpoint to confirm the API is running.
    This endpoint does not require an API key.
    """
    return {"status": "ok"}

@app.get("/")
def read_root():
    return {"message": "Welcome to the Finance API. Go to /docs for documentation."}

app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
