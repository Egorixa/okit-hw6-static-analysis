import re
import shutil
import subprocess  # nosec B404

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

REQUEST_TIMEOUT = 10
PING_TIMEOUT = 5
HOST_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9.:-]*")


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url):
        self.connection_uri = url

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        return self._post("/account/withdraw", json_body)

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        json_body = {"login": login, "session": session, "amount": balance}
        return self._post("/account/deposit", json_body)

    def get_balance(self, login: str, session: int) -> OperationResponse:
        json_body = {"login": login, "session": session}
        return self._post("/account/balance", json_body)

    def register(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        return self._post("/register", data)

    def ping(self, host: str, retry_count: int) -> bool:
        ping_path = shutil.which("ping")
        if ping_path is None or not HOST_PATTERN.fullmatch(host):
            return False
        for _ in range(retry_count + 1):
            if self._ping_once(ping_path, host):
                return True
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        data = {"login": login, "password": password}
        return self._post("/login", data)

    def logout(self, login: str, active_session: int) -> OperationResponse:
        json_body = {"login": login, "session": active_session}
        return self._post("/account/logout", json_body)

    def _post(self, path: str, json_body: dict) -> OperationResponse:
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}{path}",
                json=json_body,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))

    @staticmethod
    def _ping_once(ping_path: str, host: str) -> bool:
        try:
            result = subprocess.run(  # nosec B603
                [ping_path, "-c", "1", host],
                capture_output=True,
                timeout=PING_TIMEOUT,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return False
        return result.returncode == 0
