#!/usr/bin/env python3
"""
yfinance Data Fetcher

A module to fetch current and historical stock data using the yfinance library.
This module provides functions to get stock prices, time series data, historical data, news, and analyst recommendations.
"""
import yfinance as yf
from typing import Optional, Dict, Any, List
import pandas as pd
import time
from datetime import date, timedelta


def get_stock_price(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Gets key details for a given ticker.

    Args:
        ticker (str): The stock ticker symbol.

    Returns:
        Optional[Dict[str, Any]]: A dictionary with key stock details, or None if it fails.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        # yfinance returns an empty dict for invalid tickers, check for a key field.
        if not info or 'symbol' not in info:
            # Log the issue server-side without exposing details to the user.
            print(f"yfinance fetcher: Could not find valid data for ticker '{ticker}'.")
            return None

        # Extract only the most relevant fields to reduce bloat.
        details = {
            'symbol': info.get('symbol'),
            'longName': info.get('longName'),
            'shortName': info.get('shortName'),
            'currency': info.get('currency'),
            'exchange': info.get('exchange'),
            'marketState': info.get('marketState'),
            'regularMarketPrice': info.get('regularMarketPrice'),
            'regularMarketChange': info.get('regularMarketChange'),
            'regularMarketChangePercent': info.get('regularMarketChangePercent'),
            'regularMarketTime': info.get('regularMarketTime'),
            'previousClose': info.get('previousClose'),
            'open': info.get('open'),
            'dayLow': info.get('dayLow'),
            'dayHigh': info.get('dayHigh'),
            'regularMarketVolume': info.get('regularMarketVolume'),
            'marketCap': info.get('marketCap'),
            'fiftyTwoWeekLow': info.get('fiftyTwoWeekLow'),
            'fiftyTwoWeekHigh': info.get('fiftyTwoWeekHigh'),
            'averageDailyVolume10Day': info.get('averageDailyVolume10Day'),
            'trailingPE': info.get('trailingPE'),
            'forwardPE': info.get('forwardPE'),
            'dividendYield': info.get('dividendYield'),
            'logo_url': info.get('logo_url')
        }

        return details

    except Exception as e:
        print(f"yfinance fetcher: An error occurred for ticker '{ticker}': {e}")
        return None

def download_timeseries_data(
    tickers: str,
    period: str = "1mo",
    interval: str = "1d",
    start: Optional[str] = None,
    end: Optional[str] = None,
    prepost: bool = True,
) -> Optional[Dict[str, Any]]:
    """
    Downloads historical market data using yfinance.download().

    Args:
        tickers (str): A string of one or more ticker symbols, separated by spaces.
        period (str): The period for which to fetch historical data.
        interval (str): The data interval.
        start (Optional[str]): Start date string (YYYY-MM-DD). If provided, period is ignored.
        end (Optional[str]): End date string (YYYY-MM-D).
        prepost (bool): Include pre and post market data.

    Returns:
        Optional[Dict[str, Any]]: A dictionary containing request parameters,
                                  and the time series data, or None if it fails.
    """
    try:
        # If a start date is provided, it should take precedence over the period.
        if start:
            period = None

        # yf.download uses the globally configured proxy
        data = yf.download(
            tickers=tickers,
            period=period,
            interval=interval,
            start=start,
            end=end,
            prepost=prepost,
            progress=False,  # Don't show download progress in logs
        )

        if data.empty:
            print(f"yfinance fetcher: No data returned for tickers '{tickers}'.")
            return None

        # Standardize the DataFrame structure first
        if isinstance(data.columns, pd.MultiIndex):
            # For multiple tickers, yfinance creates a MultiIndex. Stack by ticker (level 1).
            data = data.stack(level=1).rename_axis(['Date', 'Ticker']).reset_index()
        else:
            # For a single ticker, the index is the timestamp. Move it to a column.
            data = data.reset_index()
            data['Ticker'] = tickers.upper()

        # Normalize all column names to lowercase for consistent access, handling potential tuples
        data.columns = [''.join(col).strip().lower() if isinstance(col, tuple) else col.lower() for col in data.columns]

        # Unify the date column name (could be 'date' or 'datetime' from yfinance)
        if 'datetime' in data.columns:
            data = data.rename(columns={'datetime': 'date'})

        # Ensure the date column is in datetime format and localize to UTC
        data['date'] = pd.to_datetime(data['date'])
        if data['date'].dt.tz is None:
            data['date'] = data['date'].dt.tz_localize('UTC')

        # Convert to Eastern Time for market-hour context
        data['date'] = data['date'].dt.tz_convert('America/New_York')

        # Sort by ticker and then date to ensure correct diff/pct_change calculation
        data = data.sort_values(by=['ticker', 'date'])

        # Format numerical columns for better readability
        cols_to_round_2dp = ['open', 'high', 'low', 'close', 'adj close']
        for col in cols_to_round_2dp:
            if col in data.columns:
                data[col] = data[col].round(2)
        
        if 'volume' in data.columns:
            # yfinance can return volume as float, convert to int
            data['volume'] = data['volume'].astype('int64')

        # Format the date for better readability
        if 'date' in data.columns:
            data['date'] = data['date'].dt.strftime('%Y-%m-%d %H:%M:%S')

        timeseries_list = data.to_dict(orient='records')

        parameters = {
            "tickers": tickers,
            "period": period,
            "interval": interval,
            "start": start,
            "end": end,
            "prepost": prepost,
        }

        return {
            "parameters": parameters,
            "timeseries": timeseries_list,
        }

    except Exception as e:
        print(f"yfinance fetcher: An error occurred while downloading for tickers '{tickers}': {e}")
        return None


def get_stock_history(
    ticker: str,
    period: str = "1mo",
    interval: str = "1d",
    start: Optional[str] = None,
    end: Optional[str] = None,
    prepost: bool = True,
) -> Optional[List[Dict[str, Any]]]:
    """
    Gets historical market data for a single ticker, including dividends and splits.

    Args:
        ticker (str): The stock ticker symbol.
        period (str): The period for which to fetch historical data.
        interval (str): The data interval.
        start (Optional[str]): Start date string (YYYY-MM-DD).
        end (Optional[str]): End date string (YYYY-MM-DD).
        prepost (bool): Include pre and post market data.

    Returns:
        Optional[List[Dict[str, Any]]]: A list of dictionaries with the historical data, or None if it fails.
    """
    try:
        # If a start date is provided, it should take precedence over the period.
        if start:
            period = None

        stock = yf.Ticker(ticker)
        data = stock.history(
            period=period,
            interval=interval,
            start=start,
            end=end,
            prepost=prepost,
        )

        if data.empty:
            return None

        # --- Process the DataFrame ---
        data = data.reset_index()
        data.columns = map(str.lower, data.columns)

        date_col = 'datetime' if 'datetime' in data.columns else 'date'
        
        data[date_col] = pd.to_datetime(data[date_col])
        if data[date_col].dt.tz is None:
            data[date_col] = data[date_col].dt.tz_localize('UTC')
        data[date_col] = data[date_col].dt.tz_convert('America/New_York')

        data = data.rename(columns={date_col: 'date'})
        
        # Format numerical columns
        cols_to_round = ['open', 'high', 'low', 'close', 'dividends', 'stock splits']
        for col in cols_to_round:
            if col in data.columns:
                data[col] = data[col].round(2)
        
        if 'volume' in data.columns:
            data['volume'] = data['volume'].astype('int64')

        # Format the date string
        data['date'] = data['date'].dt.strftime('%Y-%m-%d %H:%M:%S')

        return data.to_dict(orient='records')

    except Exception as e:
        print(f"yfinance fetcher: An error occurred while fetching history for ticker '{ticker}': {e}")
        return None


def get_stock_news(ticker: str) -> Optional[List[Dict[str, Any]]]:
    """
    Gets recent news articles for a given ticker.

    Args:
        ticker (str): The stock ticker symbol.

    Returns:
        Optional[List[Dict[str, Any]]]: A list of news articles, or None if it fails.
    """
    try:
        stock = yf.Ticker(ticker)
        news = stock.news
        # The news property returns a list of dictionaries directly.
        return news if news else None
    except Exception as e:
        print(f"yfinance fetcher: An error occurred while fetching news for ticker '{ticker}': {e}")
        return None


def get_analyst_recommendations(ticker: str) -> Optional[List[Dict[str, Any]]]:
    """
    Gets analyst recommendations for a given ticker.

    Args:
        ticker (str): The stock ticker symbol.

    Returns:
        Optional[List[Dict[str, Any]]]: A list of recommendations, or None if it fails.
    """
    try:
        stock = yf.Ticker(ticker)
        recs = stock.recommendations
        if recs is None or recs.empty:
            return None
        
        recs = recs.reset_index()
        recs.columns = map(str.lower, recs.columns)
        # Convert timestamp to a readable string
        if 'date' in recs.columns:
            recs['date'] = recs['date'].dt.strftime('%Y-%m-%d')

        return recs.to_dict(orient='records')
    except Exception as e:
        print(f"yfinance fetcher: An error occurred while fetching recommendations for ticker '{ticker}': {e}")
        return None
