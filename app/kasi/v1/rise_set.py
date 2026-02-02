from datetime import datetime, date, time
from typing import Annotated
from xml.etree import ElementTree

from fastapi import Depends, APIRouter, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from httpx import AsyncClient

from lib.exceptions import Error, KorestException

# noinspection HttpUrlsUsage
_ENDPOINT = "http://openapi.kasi.re.kr/openapi/service/RiseSetInfoService"

router = APIRouter(prefix="/rise_set", tags=["Rise and Set"])
bearer = HTTPBearer()


@router.get("")
async def get_rise_and_set(
    authorization: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
    latitude: Annotated[float, Query(
        key="latitude",
        title="Latitude",
        description="Latitude in degrees",
        ge=-90.0,
        le=90.0
    )],
    longitude: Annotated[float, Query(
        key="longitude",
        title="Longitude",
        description="Longitude in degrees",
        ge=-180.0,
        le=180.0,
    )],
    _date: Annotated[date, Query(
        key="date",
        title="Date",
        description="Date",
        factory=lambda: datetime.now().date()
    )]
):
    async with AsyncClient() as client:
        res = await client.get(f"{_ENDPOINT}/getLCRiseSetInfo", params={
            "serviceKey": authorization.credentials, # TODO
            "locdate": _date.strftime("%Y%m%d"),
            "latitude": latitude,
            "longitude": longitude,
            "dnYn": 'Y'
        })
    if res.status_code != 200:
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    root = ElementTree.fromstring(res.text)
    if root.tag != "response":
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    header = next(filter(lambda x: x.tag == "header", root), None)
    if header is None:
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    header = {i.tag: i.text for i in header}
    status = header.get("resultCode")
    if not status:
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)
    elif status != "00":
        _ = header.get("resultMsg")
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    body = next(filter(lambda x: x.tag == "body", root), None)
    if body is None:
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    items = next(filter(lambda x: x.tag == "items", body), None)
    if items is None:
        raise KorestException(501, Error.UNEXPECTED_RESPONSE)

    item = {i.tag: i.text if i.text else "" for i in items[0]} if len(items) > 0 else None
    if item is None:
        return {}

    return {
        "date": _date.fromisoformat(item["locdate"]),
        "region": item["location"].strip(),
        "latlng": {
            "latitude": float(item["latitudeNum"]),
            "longitude": float(item["longitudeNum"]),
        },
        "sun": {
            "rise": time.fromisoformat(item["sunrise"].strip()),
            "transit": time.fromisoformat(item["suntransit"].strip()),
            "set": time.fromisoformat(item["sunset"].strip()),
        },
        "moon": {
            "rise": time.fromisoformat(item["moonrise"].strip()),
            "transit": time.fromisoformat(item["moontransit"].strip()),
            "set": time.fromisoformat(item["moonset"].strip()),
        },
        "twilights": {
            "civil": {
                "day": time.fromisoformat(item["civilm"].strip()),
                "night": time.fromisoformat(item["civile"].strip()),
            },
            "marine": {
                "day": time.fromisoformat(item["nautm"].strip()),
                "night": time.fromisoformat(item["naute"].strip()),
            },
            "astronomy": {
                "day": time.fromisoformat(item["astm"].strip()),
                "night": time.fromisoformat(item["aste"].strip()),
            }
        }
    }
