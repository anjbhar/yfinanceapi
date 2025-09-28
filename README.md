# yFinance API

This project provides a simple FastAPI-based API to fetch financial data using the `yfinance` library. It's designed for easy deployment on platforms like Vercel.

## Features

- Get real-time stock prices.
- Fetch historical time series data (OHLCV).
- Retrieve stock history with dividends and splits.
- Get the latest news for a specific ticker.
- Fetch analyst recommendations.

## Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd yfinance-api
    ```

2.  **Create and activate a virtual environment:**
    - On Windows:
      ```bash
      python -m venv venv
      .\venv\Scripts\Activate.ps1
      ```
    - On macOS/Linux:
      ```bash
      python3 -m venv venv
      source venv/bin/activate
      ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Running the Application

To run the API locally, use the following command:

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Testing

This project uses `pytest` for testing. To run the tests, navigate to the root directory of the project and run the following command:

```bash
pytest
```

Alternatively, you can use Python's built-in `unittest` module:

```bash
python -m unittest discover tests
```

## API Endpoints

You can access the interactive API documentation at `http://127.0.0.1:8000/docs`.

Here's a summary of the available endpoints:

- `GET /stock/{ticker}`: Get the latest stock data.
- `GET /timeseries`: Get historical time series data for one or more tickers.
- `GET /history/{ticker}`: Get historical data, including dividends and splits.
- `GET /news/{ticker}`: Get recent news for a ticker.
- `GET /recommendations/{ticker}`: Get analyst recommendations.
- `GET /health`: Health check endpoint.

## Deployment

This API is configured for deployment on Vercel. Simply connect your Git repository to a Vercel project, and it will be deployed automatically. The configuration is in the `vercel.json` file.
