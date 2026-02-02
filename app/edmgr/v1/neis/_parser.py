from enum import Enum
from json import JSONDecodeError
from typing import Any, Annotated, NamedTuple

from fastapi import Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from httpx import AsyncClient

from lib import exceptions

_ENDPOINT = "https://open.neis.go.kr/hub/"

class CommonParametersRecord(NamedTuple):
    api_key: str
    page: int
    size: int


class NeisStatus(Enum):
    OK = "INFO-000"
    """정상 처리되었습니다."""
    EXAMPLE = "INFO-100"
    """(해당 자료는 단순 참고용으로만 활용하시기 바랍니다.)"""
    NO_CONTENT = "INFO-200"
    """해당하는 데이터가 없습니다."""
    BLOCKED = "INFO-300"
    """관리자에 의해 인증키 사용이 제한되었습니다."""

    UNAUTHORIZED = "ERROR-290"
    """인증키가 유효하지 않습니다. 인증키가 없는 경우, 홈페이지에서 인증키를 신청하십시오."""
    MALFORMED_REQUEST = "ERROR-300"
    """필수 값이 누락되어 있습니다. 요청인자를 참고 하십시오."""
    UNKNOWN_SERVICE = "ERROR-310"
    """해당하는 서비스를 찾을 수 없습니다. 요청인자 중 SERVICE를 확인하십시오."""
    PAGE_TYPE_ERROR = "ERROR-333"
    """요청위치 값의 타입이 유효하지 않습니다. 요청위치 값은 정수를 입력하세요."""
    OVERFLOW = "ERROR-336"
    """데이터요청은 한번에 최대 1,000건을 넘을 수 없습니다."""
    RATE_LIMITED = "ERROR-337"
    """일별 트래픽 제한을 넘은 호출입니다. 오늘은 더이상 호출할 수 없습니다."""
    UPSTREAM_FAILURE = "ERROR-500"
    """서버 오류입니다. 지속적으로 발생시 홈페이지로 문의(Q&A) 바랍니다."""
    DATABASE_FAILURE = "ERROR-600"
    """데이터베이스 연결 오류입니다. 지속적으로 발생시 홈페이지로 문의(Q&A) 바랍니다."""
    SQL_FAILURE = "ERROR-601"
    """SQL 문장 오류 입니다. 지속적으로 발생시 홈페이지로 문의(Q&A) 바랍니다."""

    # noinspection PyPep8Naming
    @staticmethod
    def handle(*, CODE: str | None, MESSAGE: str | None):
        if not CODE:
            raise exceptions.UpstreamError(exceptions.Error.NEIS_EMPTY_STATUS_CODE, details=MESSAGE)

        match NeisStatus(CODE):
            case NeisStatus.OK:
                raise RuntimeError("Unreachable code")
            case NeisStatus.EXAMPLE:
                raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE, details="참고용 데이터를 전송했습니다.")
            case NeisStatus.NO_CONTENT:
                return []
            case NeisStatus.BLOCKED:
                raise exceptions.KorestException(exceptions.Status.UNAUTHORIZED.value, exceptions.Error.BLOCKED)

            case NeisStatus.UNAUTHORIZED:
                raise exceptions.KorestException(exceptions.Status.UNAUTHORIZED.value, exceptions.Error.INVALID_KEY)
            case NeisStatus.MALFORMED_REQUEST:
                raise RuntimeError("Received BAD_REQUEST from upstream")
            case NeisStatus.UNKNOWN_SERVICE:
                raise exceptions.InternalError(exceptions.Error.RECEIVED_404)
            case NeisStatus.PAGE_TYPE_ERROR:
                raise RuntimeError("Received BAD_REQUEST from upstream")
            case NeisStatus.OVERFLOW:
                raise RuntimeError("Received BAD_REQUEST from upstream")
            case NeisStatus.RATE_LIMITED:
                raise exceptions.KorestException(exceptions.Status.RATE_LIMITED.value, exceptions.Error.RATE_LIMITED)
            case NeisStatus.UPSTREAM_FAILURE:
                raise exceptions.UpstreamError(exceptions.Error.UPSTREAM_FAILED)
            case NeisStatus.DATABASE_FAILURE:
                raise exceptions.UpstreamError(exceptions.Error.UPSTREAM_FAILED)
            case NeisStatus.SQL_FAILURE:
                raise exceptions.UpstreamError(exceptions.Error.UPSTREAM_FAILED)

        # noinspection PyUnreachableCode
        raise RuntimeError("Unreachable code")


class EndpointResponse(NamedTuple):
    size: int
    data: list[Any]


class Endpoint(Enum):
    INFO = "schoolInfo"
    INFO_CLASS = "classInfo"
    MEAL = "mealServiceDietInfo"

    # TODO: async
    async def request(self, params: CommonParametersRecord, **queries: str) -> EndpointResponse:
        async with AsyncClient() as client:
            res = await client.get(
                f"{_ENDPOINT}{self.value}",
                params={"KEY": params.api_key, "pIndex": params.page, "pSize": params.size, "Type": "json"} | queries
            )
            _ = exceptions.validate_response(res, ensure_ok=True)

        try:
            data: dict[str, Any] = res.json()
            if self.value not in data.keys():
                if len(data.keys()) == 0:
                    raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE, details="응답이 비어 있습니다.")

                if "RESULT" in data.keys():
                    try:
                        return EndpointResponse(-1, NeisStatus.handle(**(data["RESULT"])))
                    except KeyError:
                        raise exceptions.InternalError(
                            exceptions.Error.NEIS_UNKNOWN_STATUS_CODE,
                            details=f"알 수 없는 상태 코드입니다: {data["RESULT"]["CODE"]} ({data["RESULT"].get("MESSAGE")})"
                        )

                raise exceptions.UpstreamError(
                    exceptions.Error.MALFORMED_RESPONSE,
                    details=f"\"{self.value}\"을(를) 예상했지만, {set(data.keys())}이(가) 전송되었습니다."
                )

            body: list[dict[str, list[dict[str, Any]]]] = data[self.value]
            if len(body) == 0:
                raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE, details="응답이 비어 있습니다.")

            head: list[dict[str, list[dict[str, Any]]]] = list(filter(lambda x: "head" in x.keys(), body))
            if len(head) > 1:
                raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE, details="응답 구조를 파악할 수 없습니다.")
            elif len(head) < 1:
                raise exceptions.UpstreamError(exceptions.Error.NEIS_EMPTY_STATUS_CODE, details="응답 구조가 비어 있습니다.")

            head: list[dict[str, Any]] = head[0]["head"]
            if len(head) == 0:
                raise exceptions.UpstreamError(exceptions.Error.NEIS_EMPTY_STATUS_CODE, details="상태가 비어 있습니다.")
            elif len(body) != 2 or len(head) != 2:
                status: list[dict[str, str]] = list(filter(lambda x: "RESULT" in x.keys(), head))
                if len(status) > 1:
                    raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE, details="상태를 파악할 수 없습니다.")
                elif len(status) < 1:
                    raise exceptions.UpstreamError(exceptions.Error.NEIS_EMPTY_STATUS_CODE, details="상태가 비어 있습니다.")

                return EndpointResponse(-1, NeisStatus.handle(**dict(status[0])))

            count: list[dict[str, int]] = list(filter(lambda x: "list_total_count" in x.keys(), head))
            if len(count) == 0:
                raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE, details="응답 구조를 파악할 수 없습니다.")
            elif len(count) != 1:
                raise RuntimeError("Unreachable code")

            row: list[dict[str, list[dict[str, Any]]]] = list(filter(lambda x: "row" in x.keys(), body))
            if len(row) == 0:
                raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE)
            elif len(row) > 1:
                raise RuntimeError("Unreachable code")

            return EndpointResponse(count[0]["list_total_count"], row[0]["row"])
        except JSONDecodeError:
            raise exceptions.UpstreamError(exceptions.Error.MALFORMED_RESPONSE)

_key = HTTPBearer(scheme_name="Key")

def common_parameters(
        api_key: Annotated[HTTPAuthorizationCredentials, Depends(_key)],
        page: Annotated[int, Query(ge=1,alias="p")] = 1,
        size: Annotated[int, Query(ge=1,le=1000)] = 1000
) -> CommonParametersRecord:
    return CommonParametersRecord(api_key.credentials, page, size)

CommonParameters = Annotated[CommonParametersRecord, Depends(common_parameters)]
