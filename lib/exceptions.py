from enum import Enum
from typing import Any

from httpx import Response
from fastapi import HTTPException


class Status(Enum):
    UNAUTHENTICATED = 401
    UNAUTHORIZED = 403
    UNKNOWN = 404
    RATE_LIMITED = 429


# FIXME: Docstring not working
class Error(Enum):
    UPSTREAM_UNAVAILABLE = 0x00_00
    """공공데이터포털이 응답하지 않습니다. 잠시 후 다시 시도하거나, 문제가 반복될 경우 홈페이지를 확인하여 주십시오."""

    UNEXPECTED_RESPONSE = 0x00_01
    """공공데이터포털에서 예기치 못한 응답을 전송했습니다. 명세가 변경되었거나 기능이 구현되지 않았을 수 있습니다. 이슈트래커로 신고하여 주십시오."""

    MALFORMED_RESPONSE = 0x00_02
    """공공데이터포털에서 잘못된 포맷으로 응답을 전송했습니다. 잠시 후 다시 시도하거나, 문제가 반복될 경우 이슈트래커로 신고하여 주십시오."""

    UPSTREAM_FAILED = 0x00_03
    """공공데이터포털에서 예외를 전송했습니다. 잠시 후 다시 시도하거나, 문제가 반복될 경우 홈페이지를 확인하여 주십시오."""

    INVALID_KEY = 0x00_04
    """API키가 만료되었거나 유효하지 않습니다."""

    RECEIVED_404 = 0x00_05
    """공공데이터포털로부터 NOT_FOUND(404)를 수신했습니다. 잠시 후 다시 시도하거나, API가 삭제된 경우 이슈트래커로 신고하여 주십시오."""

    RATE_LIMITED = 0x00_06
    """트래픽 제한을 초과했습니다."""

    INVALID_PARAMETER = 0x00_07
    """매개변수가 잘못되었습니다."""

    BLOCKED = 0x00_FF
    """API키 이용이 금지된 것 같습니다."""


    NEIS_EMPTY_STATUS_CODE = 0x01_00
    """아무런 상태 코드도 받지 못했습니다."""

    NEIS_UNKNOWN_STATUS_CODE = 0x01_01
    """예기치 못한 상태 코드를 수신했습니다."""


class KorestException(HTTPException):
    def __init__(self, status: int, code: Error, /, *, details: str | None = None, **kwargs: Any):
        detail: dict[str, Any] = {"error": code.value, "message": code.name, "summary": code.__doc__}
        if len(kwargs) > 0:
            if details:
                raise KeyError("details and kwargs cannot be used together")
            detail["details"] = kwargs
        elif details:
            detail["details"] = details

        super().__init__(status_code=status, detail=detail)


class InternalError(KorestException):
    def __init__(self, code: Error, **kwargs):
        super().__init__(500, code, **kwargs)


class UpstreamError(KorestException):
    def __init__(self, code: Error, **kwargs):
        super().__init__(502, code, **kwargs)


def validate_response(response: Response, /, *, ensure_ok: bool = False) -> bool:
    if response.status_code in range(200, 400):
        return True

    if response.status_code in range(500, 600):
        raise KorestException(503, Error.UPSTREAM_UNAVAILABLE)

    if ensure_ok:
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    return False
