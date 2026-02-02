from typing import Annotated

from fastapi import APIRouter, Query, Request, Path
from korest.edmgr import ListClassesResponse
from lib.response import MessageResponse

from .._types import OfficeId
from ._parser import Endpoint, CommonParameters


router = APIRouter(prefix = "/{office}/{org}")

@router.get("/classes")
async def list_classes(
        request: Request,
        params: CommonParameters,
        office: Annotated[OfficeId, Path(alias="office")],
        org: Annotated[int, Path(alias="org")],
        year: Annotated[int | None, Query(alias="year")] = None,
        grade: Annotated[int | None, Query(alias="grade")] = None,
        affiliation: Annotated[str | None, Query(alias="affiliation")] = None,
        department: Annotated[str | None, Query(alias="department")] = None,
):
    queries: dict[str, str] = {"ATPT_OFCDC_SC_CODE": office, "SD_SCHUL_CODE": str(org)}
    if year:
        queries["AY"] = str(year)
    if grade:
        queries["GRADE"] = str(grade)
    if affiliation:
        queries["ORD_SC_NM"] = affiliation
    if department:
        queries["DDDEP_NM"] = department

    res = await Endpoint.INFO_CLASS.request(params, **queries)
    classes_map: dict[int, ListClassesResponse.Classes] = {}

    for data in res.data:
        classes = classes_map.get(int(data["AY"]))
        if not classes:
            classes = ListClassesResponse.Classes()
            classes_map[int(data["AY"])] = classes

        cls = classes.classes.add()
        cls.index = int(data["CLASS_NM"])
        cls.grade = int(data["GRADE"])
        cls.department.name = data["DDDEP_NM"]
        cls.department.affiliation.name = data["ORD_SC_NM"]

    return MessageResponse(request, ListClassesResponse(classes_map=classes_map))
