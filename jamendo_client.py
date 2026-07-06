import httpx

JAMENDO_BASE_URL = "https://api.jamendo.com/v3.0"
CLIENT_ID = "c6d5d7b9"



class JamendoClient:
    def __init__(self, client_id: str = CLIENT_ID, base_url: str = JAMENDO_BASE_URL):
        self._client_id = client_id
        self._http = httpx.Client(base_url=base_url)

    def get_tracks(self, offset: int = 0, limit: int = 200) -> list[dict]:
        response = self._http.get(
            "/tracks",
            params={
                "client_id": self._client_id,
                "format": "json",
                "limit": limit,
                "offset": offset,
            },
        )
        response.raise_for_status()
        return response.json()["results"]

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "JamendoClient":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
