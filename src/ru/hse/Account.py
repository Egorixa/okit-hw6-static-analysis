from typing import Callable, Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse

StorageCall = Callable[[IAccountDataSource, int], OperationResponse]

WITHDRAW_CODES = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.INCORRECT_SESSION,
        OperationResponse.NOT_LOGGED,
        OperationResponse.NO_MONEY,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.SUCCEED,
    }
)
DEPOSIT_CODES = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.NOT_LOGGED,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.SUCCEED,
    }
)
BALANCE_CODES = frozenset(
    {
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.NOT_LOGGED,
        OperationResponse.INCORRECT_SESSION,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.SUCCEED,
    }
)
ERROR_RESPONSES = {
    OperationResponse.CONNECTION_ERROR: OperationResponse.CONNECTION_ERROR_RESPONSE,
    OperationResponse.NOT_LOGGED: OperationResponse.NOT_LOGGED_RESPONSE,
    OperationResponse.INCORRECT_SESSION: OperationResponse.INCORRECT_SESSION_RESPONSE,
}


class Account:
    def __init__(self, login):
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        return self._call_storage(
            lambda storage, session: storage.withdraw(self.login, session, amount),
            WITHDRAW_CODES,
        )

    def deposit(self, amount: float) -> OperationResponse:
        return self._call_storage(
            lambda storage, session: storage.deposit(self.login, session, amount),
            DEPOSIT_CODES,
        )

    def get_balance(self) -> OperationResponse:
        return self._call_storage(
            lambda storage, session: storage.get_balance(self.login, session),
            BALANCE_CODES,
        )

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data

    def _call_storage(
        self, call: StorageCall, expected_codes: frozenset[int]
    ) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = call(self.storage, self.active_session)
        if response.code not in expected_codes:
            return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in ERROR_RESPONSES:
            return ERROR_RESPONSES[response.code]
        # SUCCEED и NO_MONEY несут в теле баланс
        if isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
