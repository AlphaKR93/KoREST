from datetime import datetime
from typing import Annotated, Any, cast, get_args

from fastapi import APIRouter, Query, Request
from korest.edmgr import Office, Institution, InstitutionSearchResponse

from lib.response import MessageResponse

from .._types import InstitutionType, FoundationType, OfficeId
from ._parser import CommonParameters, Endpoint
from .info import router as _info
from .meal import router as _meal

import alpha93.protox as protox


router = APIRouter(prefix="/neis", tags=["NEIS OpenAPI"])
router.include_router(_info)
router.include_router(_meal)


def _strip(value: str | None, /) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if len(stripped) > 0 else None

def _set_or_clear(obj: Any, attr: str, value: Any | None, /):
    if value:
        setattr(obj, attr, value)

# noinspection PyPep8Naming,PyUnusedLocal
def _todata(obj: Institution, /, *, ATPT_OFCDC_SC_CODE: str, ATPT_OFCDC_SC_NM: str, SD_SCHUL_CODE: str,
            SCHUL_NM: str, ENG_SCHUL_NM: str | None, SCHUL_KND_SC_NM: str, LCTN_SC_NM: str, JU_ORG_NM: str,
            FOND_SC_NM: str, ORG_RDNZC: str, ORG_RDNMA: str, ORG_RDNDA: str, ORG_TELNO: str, HMPG_ADRES: str,
            COEDU_SC_NM: str, ORG_FAXNO: str, HS_SC_NM: str, INDST_SPECL_CCCCL_EXST_YN: str, HS_GNRL_BUSNS_SC_NM: str,
            SPCLY_PURPS_HS_ORD_NM: str | None, ENE_BFE_SEHF_SC_NM: str, DGHT_SC_NM: str, FOND_YMD: str, FOAS_MEMRD: str,
            LOAD_DTM: str):
    try:
        obj.code = int(SD_SCHUL_CODE)
    except ValueError:
        return

    obj.name = SCHUL_NM
    _set_or_clear(obj, "name_en", _strip(ENG_SCHUL_NM))
    obj.type=protox.find_by_string(Institution.Type, SCHUL_KND_SC_NM, default=Institution.Type.OTHERS)
    _set_or_clear(obj, "type_detail", SCHUL_KND_SC_NM if SCHUL_KND_SC_NM not in get_args(InstitutionType) else None)
    obj.rlg_name=LCTN_SC_NM
    obj.affiliated_office=cast(Office, Office.Value(ATPT_OFCDC_SC_CODE))
    obj.jurisdiction_name=JU_ORG_NM
    obj.foundation_type=protox.find_by_string(Institution.FoundationType, FOND_SC_NM)
    _set_or_clear(obj, "is_girls_school", {"남": False, "여": True}.get(COEDU_SC_NM))
    _set_or_clear(obj, "is_early_entrance", {"후기": False,"전기": True}.get(ENE_BFE_SEHF_SC_NM))
    _set_or_clear(obj, "is_night_time", {"주": False, "야": True}.get(DGHT_SC_NM))
    _set_or_clear(obj, "is_vocational_high_school", {"일반계": False, "전문계": True}.get(HS_GNRL_BUSNS_SC_NM))
    obj.has_industrial_special_class={"Y": True, "N": False}[INDST_SPECL_CCCCL_EXST_YN]
    obj.contact=ORG_TELNO
    obj.fax=ORG_FAXNO
    obj.website=HMPG_ADRES
    obj.address=ORG_RDNMA
    obj.address_detail=ORG_RDNDA
    obj.post_number=int(ORG_RDNZC)
    obj.foundation_date=datetime.strptime(FOND_YMD, "%Y%m%d").date().isoformat()
    obj.anniversary_date=datetime.strptime(FOAS_MEMRD, "%Y%m%d").date().isoformat()
    obj.last_update=datetime.strptime(LOAD_DTM, "%Y%m%d").date().isoformat()

    if obj.type == Institution.Type.HIGH:
        obj.type_high_school = protox.find_by_string(Institution.HighSchoolType, HS_SC_NM)
        _set_or_clear(obj, "type_special_purpose", protox.find_by_string(Institution.SpecialPurposeType, SPCLY_PURPS_HS_ORD_NM) if SPCLY_PURPS_HS_ORD_NM else None)

@router.get("/search", name="교육기관 검색")
async def search_institution(
        request: Request,
        params: CommonParameters,
        query: Annotated[str | None, Query(alias="q")] = None,
        #office: Annotated[OfficeName | None, Query(alias="office")] = None,
        office_id: Annotated[OfficeId | None, Query(alias="office_id")] = None,
        kind: Annotated[InstitutionType | str | None, Query(alias="type")] = None,
        rlg: Annotated[str | None, Query(alias="rlg", description="학교가 위치한 광역자치단체명.")] = None,
        foundation: Annotated[FoundationType | None, Query(alias="foundation")] = None,
):
    queries: dict[str, str] = {}

    if query:
        queries["SCHUL_NM"] = query

    #if office and office_id:
    #    raise ValueError("office and office_id cannot be specified together")
    #elif office:
    #    queries["ATPT_OFCDC_SC_CODE"] = protox.find_by_string(Office, office)
    #elif office_id:
    if office_id:
        queries["ATPT_OFCDC_SC_CODE"] = office_id

    if kind:
        queries["SCHUL_KND_SC_NM"] = kind

    if rlg:
        queries["LCTN_SC_NM"] = rlg

    if foundation:
        queries["FOND_SC_NM"] = foundation

    res = await Endpoint.INFO.request(params, **queries)
    ret = InstitutionSearchResponse()

    for data in res.data:
        _todata(ret.institutions.add(), **data)

    return MessageResponse(request, ret)
