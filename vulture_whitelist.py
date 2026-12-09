# Ложные срабатывания vulture, разбор в отчёте.
from vulture.whitelist_utils import Whitelist

_ = Whitelist()

# src: метод интерфейса IAuthorizationSource и его реализация в ApiClient
_.ping

# src: класс используется только в tests/, которые не входят в проверку src
Client

# src: предопределённые ответы, публичный API класса OperationResponse
ACCOUNT_MANAGER_RESPONSE
NO_USER_INCORRECT_PASSWORD_RESPONSE
UNDEFINED_ERROR_RESPONSE
SUCCEED_RESPONSE
NO_MONEY_RESPONSE
ENCODING_ERROR_RESPONSE
ALREADY_INITIATED_RESPONSE
NULL_ARGUMENT_EXCEPTION
_.ACCOUNT_MANAGER_RESPONSE
_.NO_USER_INCORRECT_PASSWORD_RESPONSE
_.UNDEFINED_ERROR_RESPONSE
_.SUCCEED_RESPONSE
_.NO_MONEY_RESPONSE
_.ENCODING_ERROR_RESPONSE
_.ALREADY_INITIATED_RESPONSE
_.NULL_ARGUMENT_EXCEPTION
