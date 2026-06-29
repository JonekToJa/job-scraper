import requests

# Many job boards reject the default "python-requests" User-Agent with a 403,
# so present a normal browser UA. Polish sites also prefer a pl Accept-Language.
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.8",
}


def get_request(url: str):
    """
    Sends a GET request to the specified URL and returns the response.

    Args:
        url (str): The URL to send the request to.

    Returns:
        requests.Response or None: The response object if successful, None if an error occurs.
    """
    try:
        response = requests.get(url, headers=DEFAULT_HEADERS, timeout=15)
        response.raise_for_status()

        print(f"Successfully visited {url}")
        return response

    except Exception as e:
        print(e)
        print(f"Failed to visit {url}")
        return None
