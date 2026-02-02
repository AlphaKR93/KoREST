from dataclasses import dataclass
from datetime import date as _date, datetime
from typing import Annotated, NamedTuple

from fastapi import APIRouter, Path, Query

from ._parser import Endpoint, CommonParameters
from lib import exceptions

import re


router = APIRouter(prefix="/meal")
_epoch = _date(1970, 1, 1)
_allergic_pattern = r"\((\.?1?\d)+\)"


def kg(value: float | None) -> float | None:
    return value * 1_000 if value else None

def mg(value: float | None) -> float | None:
    return value / 1_000 if value else None

def ug(value: float | None) -> float | None:
    return value / 1_000_000 if value else None


@dataclass
class Nutrition:
    """
    영양정보. 단위는 그램(g)으로 통일함.


    ### Reference:

    - [NutritionRecord](https://developer.android.com/reference/kotlin/androidx/health/connect/client/records/NutritionRecord)
    - [Nutrition type identifiers](https://developer.apple.com/documentation/healthkit/nutrition-type-identifiers)
    """

    carbohydrate: float | None = None
    protein: float | None = None
    fat: float | None = None
    saturated_fat: float | None = None
    unsaturated_fat: float | None = None
    mono_unsaturated_fat: float | None = None
    poly_unsaturated_fat: float | None = None
    trans_fat: float | None = None
    cholesterol: float | None = None
    water: float | None = None
    caffeine: float | None = None

    sugar: float | None = None
    """당."""

    dietary_fiber: float | None = None
    """식이섬유."""

    vitamin_a: float | None = None
    """레티놀. (RE)"""

    vitamin_a_active: float | None = None
    """레티놀. (RAE)"""

    vitamin_b1: float | None = None
    """티아민."""

    vitamin_b2: float | None = None
    """리보플라빈."""

    vitamin_b3: float | None = None
    """나이아신."""

    vitamin_b5: float | None = None
    """판토텐산."""

    vitamin_b6: float | None = None
    """비타민 B6 (피리독신)."""

    vitamin_b7: float | None = None
    """바이오틴."""

    vitamin_b9: float | None = None
    """엽산."""

    folic_acid: float | None = None
    """합성엽산."""

    vitamin_b12: float | None = None
    """비타민 B12 (코발라민)."""

    vitamin_c: float | None = None
    vitamin_d: float | None = None
    vitamin_e: float | None = None
    vitamin_k: float | None = None

    sodium: float | None = None # Na
    magnesium: float | None = None # Mg
    phosphorus: float | None = None # P
    chloride: float | None = None # Cl
    potassium: float | None = None # K
    calcium: float | None = None # Ca
    chromium: float | None = None # Cr
    manganese: float | None = None # Mn
    iron: float | None = None # Fe
    copper: float | None = None # Cu
    zinc: float | None = None # Zn
    selenium: float | None = None # Se
    molybdenum: float | None = None # Mo
    iodine: float | None = None # I


@dataclass
class Dish:
    """
    요리.
    """

    name: str
    """요리명."""

    allergies: int = 0
    """알레르기 분류."""

    calories: float | None = None
    """열량. (cal)"""

    nutrition: Nutrition | None = None
    """영양정보."""


@dataclass
class Meal:
    """
    식단.
    """

    name: str
    """식단명."""

    code: str
    """식단 코드."""

    menu: list[Dish]
    """식단표."""

    calories: float
    """총 열량. (cal)"""

    nutrition: Nutrition
    """총 영양정보."""

    place_of_origins: dict[str, str]
    """원산지 정보."""

    updated_time: datetime | None = None
    """수정 일자."""

    note: str | None = None
    """비고."""


class MealWrapper(NamedTuple):
    date: _date
    meal: Meal


# noinspection PyPep8Naming,PyUnusedLocal
def asdata(*, ATPT_OFCDC_SC_CODE: str, ATPT_OFCDC_SC_NM: str, SD_SCHUL_CODE: str, SCHUL_NM: str, MMEAL_SC_CODE: str,
           MMEAL_SC_NM: str, MLSV_YMD: str, MLSV_FGR: str, DDISH_NM: str, ORPLC_INFO: str, CAL_INFO: str, NTR_INFO: str,
           MLSV_FROM_YMD: str, MLSV_TO_YMD: str, LOAD_DTM: str) -> MealWrapper:
    name = MMEAL_SC_NM
    updated_time = datetime.strptime(LOAD_DTM, "%Y%m%d")

    # noinspection PyTypeChecker
    calories: float = kg(float(CAL_INFO.replace(" Kcal", "")))

    place_of_origins = {i[0]: i[1] for i in map(lambda x: x.split(" : "), ORPLC_INFO.split("<br/>")) if i[0] != "비고"}
    note = filter(lambda x: x.startswith("비고 : "), ORPLC_INFO.split("<br/>")).__next__().split(":")[1].strip()
    if len(note) == 0: note = None

    menu: list[Dish] = []
    for dish in DDISH_NM.split("<br/>"):
        match = re.search(_allergic_pattern, dish)
        if not match:
            menu.append(Dish(dish.strip()))
            continue

        allergies = 0b1
        match_str = match.group()

        for allergic_id in map(int, match_str[1:-1].split(".")):
            allergies |= 0b1 << allergic_id

        menu.append(Dish(dish[:~len(match_str)].strip(), allergies >> 1))

    nutrients: dict[str, float] = {i[0]: float(i[1]) for i in map(lambda x: x.split(" : "), NTR_INFO.split("<br/>"))}
    nutrition = Nutrition(
        carbohydrate=nutrients.get("탄수화물(g)"),
        protein=nutrients.get("단백질(g)"),
        fat=nutrients.get("지방(g)"),
        vitamin_a=ug(nutrients.get("비타민A(R.E)")),
        vitamin_b1=mg(nutrients.get("티아민(mg)")),
        vitamin_b2=mg(nutrients.get("리보플라빈(mg)")),
        vitamin_c=mg(nutrients.get("비타민C(mg)")),
        calcium=mg(nutrients.get("칼슘(mg)")),
        iron=mg(nutrients.get("철분(mg)")),
    )

    meal = Meal(name, MMEAL_SC_CODE, menu, calories, nutrition, place_of_origins, updated_time, note)
    return MealWrapper(date=datetime.strptime(MLSV_YMD, "%Y%m%d").date(), meal=meal)


@router.get("/")
def get_meals(
        params: CommonParameters,
        office: Annotated[str, Query()],
        school: Annotated[str, Query()],
        start_date: Annotated[int | None, Query()] = None,
        select: Annotated[str | None, Query()] = None,
):
    now = _date.today()
    return get_meals(params, now.year, now.month, office, school, start_date, select)

@router.get("/{year}")
def get_meals(
        params: CommonParameters,
        year: Annotated[int, Path()],
        office: Annotated[str, Query()],
        school: Annotated[str, Query()],
        start_date: Annotated[int | None, Query()] = None,
        select: Annotated[str | None, Query()] = None,
):
    return get_meals(params, year, 1, office, school, start_date, select)

@router.get("/{year}/{month}")
def get_meals(
        params: CommonParameters,
        year: Annotated[int, Path(ge=1970, le=2149)],
        month: Annotated[int, Path(ge=1, le=12)],
        office: Annotated[str, Query()],
        school: Annotated[str, Query()],
        start_date: Annotated[int | None, Query(ge=1,le=31)] = None,
        select: Annotated[str | None, Query()] = None,
):
    if not year or not month or not start_date:
        now = _date.today()
        if not year: year = now.year
        if not month: month = now.month
        if not start_date: start_date = now.day

    # noinspection PyTypeChecker
    res = Endpoint.MEAL.request(
        params,
        pIndex=params.page,
        pSize=params.size,
        ATPT_OFCDC_SC_CODE=office,
        SD_SCHUL_CODE=school,
        MLSV_FROM_YMD=_date(year, month, start_date).strftime("%Y%m%d"),
        **({"MMEAL_SC_CODE": select} if select else {})
    )

    # TODO: FastAPI - Set response header (X-Content-Size)
    try:
        parsed = [asdata(**i) for i in res.data]
    except TypeError as _:
        raise exceptions.KorestException(501, exceptions.Error.UNEXPECTED_RESPONSE)

    response: dict[int, dict[str, Meal]] = {}
    for i in parsed:
        days = (i.date - _epoch).days
        if days not in response.keys():
            response[days] = {}

        response[days][i.meal.code] = i.meal

    return response

@router.get("/{year}/{month}/{day}")
def get_meal_exact(
        params: CommonParameters,
        year: Annotated[int, Path(ge=1970, le=2149)],
        month: Annotated[int, Path(ge=1, le=12)],
        day: Annotated[int | None, Path(ge=1,le=31)],
        office: Annotated[str, Query()],
        school: Annotated[str, Query()],
        select: Annotated[str | None, Query()] = None,
):
    # noinspection PyTypeChecker
    res = Endpoint.MEAL.request(
        params,
        pIndex=params.page,
        pSize=params.size,
        ATPT_OFCDC_SC_CODE=office,
        SD_SCHUL_CODE=school,
        MLSV_YMD=_date(year, month, day).strftime("%Y%m%d"),
        **({"MMEAL_SC_CODE": select} if select else {})
    )

    # TODO: FastAPI - Set response header (X-Content-Size)
    try:
        parsed = [asdata(**i) for i in res.data]
    except TypeError as _:
        raise exceptions.KorestException(501, exceptions.Error.UNEXPECTED_RESPONSE)

    response: dict[int, dict[str, Meal]] = {}
    for i in parsed:
        days = (i.date - _epoch).days
        if days not in response.keys():
            response[days] = {}

        response[days][i.meal.code] = i.meal

    return response
