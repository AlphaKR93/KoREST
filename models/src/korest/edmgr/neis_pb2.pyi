from alpha93.protox import descriptor_pb2 as _descriptor_pb2
from korest.edmgr import edmgr_pb2 as _edmgr_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Institution(_message.Message):
    class Type(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        DAYCARE: _ClassVar[Institution.Type]
        KINDERGARTEN: _ClassVar[Institution.Type]
        ELEMENTARY: _ClassVar[Institution.Type]
        MIDDLE: _ClassVar[Institution.Type]
        HIGH: _ClassVar[Institution.Type]
        SPECIAL: _ClassVar[Institution.Type]
        OTHERS: _ClassVar[Institution.Type]
        VARIOUS: _ClassVar[Institution.Type]
    DAYCARE: Institution.Type
    KINDERGARTEN: Institution.Type
    ELEMENTARY: Institution.Type
    MIDDLE: Institution.Type
    HIGH: Institution.Type
    SPECIAL: Institution.Type
    OTHERS: Institution.Type
    VARIOUS: Institution.Type
    class FoundationType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        NATIONAL: _ClassVar[Institution.FoundationType]
        PUBLIC: _ClassVar[Institution.FoundationType]
        PROPRIETARY: _ClassVar[Institution.FoundationType]
        OVERSEAS: _ClassVar[Institution.FoundationType]
        OTHER: _ClassVar[Institution.FoundationType]
    NATIONAL: Institution.FoundationType
    PUBLIC: Institution.FoundationType
    PROPRIETARY: Institution.FoundationType
    OVERSEAS: Institution.FoundationType
    OTHER: Institution.FoundationType
    class HighSchoolType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        GENERAL: _ClassVar[Institution.HighSchoolType]
        AUTONOMY: _ClassVar[Institution.HighSchoolType]
        SPECIAL_PURPOSE: _ClassVar[Institution.HighSchoolType]
        SPECIALIZED: _ClassVar[Institution.HighSchoolType]
    GENERAL: Institution.HighSchoolType
    AUTONOMY: Institution.HighSchoolType
    SPECIAL_PURPOSE: Institution.HighSchoolType
    SPECIALIZED: Institution.HighSchoolType
    class SpecialPurposeType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        SCIENCE: _ClassVar[Institution.SpecialPurposeType]
        FOREIGN: _ClassVar[Institution.SpecialPurposeType]
        INTERNATIONAL: _ClassVar[Institution.SpecialPurposeType]
        ARTS: _ClassVar[Institution.SpecialPurposeType]
        SPORTS: _ClassVar[Institution.SpecialPurposeType]
        INDUSTRIAL: _ClassVar[Institution.SpecialPurposeType]
    SCIENCE: Institution.SpecialPurposeType
    FOREIGN: Institution.SpecialPurposeType
    INTERNATIONAL: Institution.SpecialPurposeType
    ARTS: Institution.SpecialPurposeType
    SPORTS: Institution.SpecialPurposeType
    INDUSTRIAL: Institution.SpecialPurposeType
    NAME_FIELD_NUMBER: _ClassVar[int]
    NAME_EN_FIELD_NUMBER: _ClassVar[int]
    CODE_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    TYPE_DETAIL_FIELD_NUMBER: _ClassVar[int]
    RLG_NAME_FIELD_NUMBER: _ClassVar[int]
    AFFILIATED_OFFICE_FIELD_NUMBER: _ClassVar[int]
    JURISDICTION_NAME_FIELD_NUMBER: _ClassVar[int]
    FOUNDATION_TYPE_FIELD_NUMBER: _ClassVar[int]
    TYPE_HIGH_SCHOOL_FIELD_NUMBER: _ClassVar[int]
    TYPE_SPECIAL_PURPOSE_FIELD_NUMBER: _ClassVar[int]
    IS_GIRLS_SCHOOL_FIELD_NUMBER: _ClassVar[int]
    IS_EARLY_ENTRANCE_FIELD_NUMBER: _ClassVar[int]
    IS_NIGHT_TIME_FIELD_NUMBER: _ClassVar[int]
    IS_VOCATIONAL_HIGH_SCHOOL_FIELD_NUMBER: _ClassVar[int]
    HAS_INDUSTRIAL_SPECIAL_CLASS_FIELD_NUMBER: _ClassVar[int]
    CONTACT_FIELD_NUMBER: _ClassVar[int]
    FAX_FIELD_NUMBER: _ClassVar[int]
    WEBSITE_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_FIELD_NUMBER: _ClassVar[int]
    ADDRESS_DETAIL_FIELD_NUMBER: _ClassVar[int]
    POST_NUMBER_FIELD_NUMBER: _ClassVar[int]
    FOUNDATION_DATE_FIELD_NUMBER: _ClassVar[int]
    ANNIVERSARY_DATE_FIELD_NUMBER: _ClassVar[int]
    LAST_UPDATE_FIELD_NUMBER: _ClassVar[int]
    name: str
    name_en: str
    code: int
    type: Institution.Type
    type_detail: str
    rlg_name: str
    affiliated_office: _edmgr_pb2.Office
    jurisdiction_name: str
    foundation_type: Institution.FoundationType
    type_high_school: Institution.HighSchoolType
    type_special_purpose: Institution.SpecialPurposeType
    is_girls_school: bool
    is_early_entrance: bool
    is_night_time: bool
    is_vocational_high_school: bool
    has_industrial_special_class: bool
    contact: str
    fax: str
    website: str
    address: str
    address_detail: str
    post_number: int
    foundation_date: str
    anniversary_date: str
    last_update: str
    def __init__(self, name: _Optional[str] = ..., name_en: _Optional[str] = ..., code: _Optional[int] = ..., type: _Optional[_Union[Institution.Type, str]] = ..., type_detail: _Optional[str] = ..., rlg_name: _Optional[str] = ..., affiliated_office: _Optional[_Union[_edmgr_pb2.Office, str]] = ..., jurisdiction_name: _Optional[str] = ..., foundation_type: _Optional[_Union[Institution.FoundationType, str]] = ..., type_high_school: _Optional[_Union[Institution.HighSchoolType, str]] = ..., type_special_purpose: _Optional[_Union[Institution.SpecialPurposeType, str]] = ..., is_girls_school: _Optional[bool] = ..., is_early_entrance: _Optional[bool] = ..., is_night_time: _Optional[bool] = ..., is_vocational_high_school: _Optional[bool] = ..., has_industrial_special_class: _Optional[bool] = ..., contact: _Optional[str] = ..., fax: _Optional[str] = ..., website: _Optional[str] = ..., address: _Optional[str] = ..., address_detail: _Optional[str] = ..., post_number: _Optional[int] = ..., foundation_date: _Optional[str] = ..., anniversary_date: _Optional[str] = ..., last_update: _Optional[str] = ...) -> None: ...

class GradeClass(_message.Message):
    class Department(_message.Message):
        class Affiliation(_message.Message):
            NAME_FIELD_NUMBER: _ClassVar[int]
            name: str
            def __init__(self, name: _Optional[str] = ...) -> None: ...
        NAME_FIELD_NUMBER: _ClassVar[int]
        AFFILIATION_FIELD_NUMBER: _ClassVar[int]
        name: str
        affiliation: GradeClass.Department.Affiliation
        def __init__(self, name: _Optional[str] = ..., affiliation: _Optional[_Union[GradeClass.Department.Affiliation, _Mapping]] = ...) -> None: ...
    INDEX_FIELD_NUMBER: _ClassVar[int]
    GRADE_FIELD_NUMBER: _ClassVar[int]
    DEPARTMENT_FIELD_NUMBER: _ClassVar[int]
    index: int
    grade: int
    department: GradeClass.Department
    def __init__(self, index: _Optional[int] = ..., grade: _Optional[int] = ..., department: _Optional[_Union[GradeClass.Department, _Mapping]] = ...) -> None: ...

class InstitutionSearchResponse(_message.Message):
    INSTITUTIONS_FIELD_NUMBER: _ClassVar[int]
    institutions: _containers.RepeatedCompositeFieldContainer[Institution]
    def __init__(self, institutions: _Optional[_Iterable[_Union[Institution, _Mapping]]] = ...) -> None: ...

class ListClassesResponse(_message.Message):
    class ClassesMapEntry(_message.Message):
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: int
        value: ListClassesResponse.Classes
        def __init__(self, key: _Optional[int] = ..., value: _Optional[_Union[ListClassesResponse.Classes, _Mapping]] = ...) -> None: ...
    class Classes(_message.Message):
        CLASSES_FIELD_NUMBER: _ClassVar[int]
        classes: _containers.RepeatedCompositeFieldContainer[GradeClass]
        def __init__(self, classes: _Optional[_Iterable[_Union[GradeClass, _Mapping]]] = ...) -> None: ...
    CLASSES_MAP_FIELD_NUMBER: _ClassVar[int]
    classes_map: _containers.MessageMap[int, ListClassesResponse.Classes]
    def __init__(self, classes_map: _Optional[_Mapping[int, ListClassesResponse.Classes]] = ...) -> None: ...
