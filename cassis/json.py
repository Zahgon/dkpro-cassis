import base64
import json
import math
from collections import OrderedDict, defaultdict
from io import TextIOBase, TextIOWrapper
from math import isnan
from typing import Union, IO, Optional, Dict, List
from toposort import toposort_flatten

from cassis.cas import NAME_DEFAULT_SOFA, Cas, IdGenerator, Sofa, View
from cassis.typesystem import (
    TYPE_NAME_ANNOTATION,
    TypeSystem,
    is_predefined,
    merge_typesystems,
    TYPE_NAME_SOFA,
    FEATURE_BASE_NAME_SOFAARRAY,
    array_type_name_for_type,
    FEATURE_BASE_NAME_SOFASTRING,
    FEATURE_BASE_NAME_SOFAID,
    FEATURE_BASE_NAME_SOFAMIME,
    FEATURE_BASE_NAME_SOFANUM,
    FEATURE_BASE_NAME_SOFAURI,
    TYPE_NAME_FS_ARRAY,
    TYPE_NAME_BYTE_ARRAY,
    TYPE_NAME_FLOAT_ARRAY,
    TYPE_NAME_DOUBLE_ARRAY,
    TypeSystemMode,
    TYPE_NAME_DOCUMENT_ANNOTATION,
    Type,
    Feature,
    TYPE_NAME_TOP,
    is_primitive_array,
    TYPE_NAME_FLOAT,
    TYPE_NAME_DOUBLE,
    element_type_name_for_array_type,
    is_primitive,
    is_array,
)

RESERVED_FIELD_PREFIX = "%"
REF_FEATURE_PREFIX = "@"
NUMBER_FEATURE_PREFIX = "#"
ANCHOR_FEATURE_PREFIX = "^"
TYPE_FIELD = RESERVED_FIELD_PREFIX + "TYPE"
RANGE_FIELD = RESERVED_FIELD_PREFIX + "RANGE"
TYPES_FIELD = RESERVED_FIELD_PREFIX + "TYPES"
FEATURES_FIELD = RESERVED_FIELD_PREFIX + "FEATURES"
VIEWS_FIELD = RESERVED_FIELD_PREFIX + "VIEWS"
VIEW_SOFA_FIELD = RESERVED_FIELD_PREFIX + "SOFA"
VIEW_MEMBERS_FIELD = RESERVED_FIELD_PREFIX + "MEMBERS"
FEATURE_STRUCTURES_FIELD = RESERVED_FIELD_PREFIX + "FEATURE_STRUCTURES"
NAME_FIELD = RESERVED_FIELD_PREFIX + "NAME"
SUPER_TYPE_FIELD = RESERVED_FIELD_PREFIX + "SUPER_TYPE"
DESCRIPTION_FIELD = RESERVED_FIELD_PREFIX + "DESCRIPTION"
ELEMENT_TYPE_FIELD = RESERVED_FIELD_PREFIX + "ELEMENT_TYPE"
MULTIPLE_REFERENCES_ALLOWED_FIELD = RESERVED_FIELD_PREFIX + "MULTIPLE_REFERENCES_ALLOWED"
ID_FIELD = RESERVED_FIELD_PREFIX + "ID"
FLAGS_FIELD = RESERVED_FIELD_PREFIX + "FLAGS"
FLAG_DOCUMENT_ANNOTATION = "DocumentAnnotation"
ARRAY_SUFFIX = "[]"
ELEMENTS_FIELD = RESERVED_FIELD_PREFIX + "ELEMENTS"
NAN_VALUE = "NaN"
POSITIVE_INFINITE_VALUE = "Infinity"
POSITIVE_INFINITE_VALUE_ABBR = "Inf"
NEGATIVE_INFINITE_VALUE = "-Infinity"
NEGATIVE_INFINITE_VALUE_ABBR = "-Inf"


def load_cas_from_json(
    source: Union[IO, str], typesystem: TypeSystem = None, lenient: bool = False, merge_typesystem: bool = True
) -> Cas:
    """Loads a CAS from a JSON source.

    Args:
        source: The JSON source. If `source` is a string, then it is assumed to be an JSON string.
            If `source` is a file-like object, then the data is read from it.
        typesystem: The type system that belongs to this CAS. If `None`, an empty type system is provided.
        lenient: If `True`, unknown Types will be ignored. If `False`, unknown Types will cause an exception.
            The default is `False`.

    Returns:
        The deserialized CAS

    """
    pass


class CasJsonDeserializer:
    def __init__(self):
        self._max_xmi_id = 0
        self._max_sofa_num = 0
        self._post_processors = []

    def deserialize(
        self,
        source: Union[IO, str],
        typesystem: Optional[TypeSystem] = None,
        lenient: bool = False,
        merge_typesystem: bool = True,
    ) -> Cas:
        pass

    def _parse_type(self, typesystem: TypeSystem, type_name: str, json_type: Dict[str, any]):
        pass

    def _parse_features(self, typesystem: TypeSystem, type_name: str, json_type: Dict[str, any]):
        pass

    def _get_or_create_view(
        self, cas: Cas, view_name: str, fs_id: Optional[int] = None, sofa_num: Optional[int] = None
    ) -> Cas:
        pass

    def _parse_view(self, cas: Cas, view_name: str, json_view: Dict[str, any], feature_structures: Dict[str, any]):
        pass

    def _parse_sofa(self, cas: Cas, fs_id: int, json_fs: Dict[str, any], feature_structures: Dict[int, any]) -> Sofa:
        pass

    def _parse_feature_structure(
        self, typesystem: TypeSystem, fs_id: int, json_fs: Dict[str, any], feature_structures: Dict[int, any]
    ):
        pass

    def _parse_float_value(self, value: Union[str, float]) -> float:
        pass

    def _parse_primitive_array(self, type_name: str, elements: [list, str]) -> List:
        pass

    def _resolve_references(self, fs, ref_features: Dict[str, any], feature_structures: Dict[int, any]):
        pass

    def _strip_reserved_json_keys(
        self,
        attributes: Dict[str, any],
    ):
        pass


class CasJsonSerializer:
    _COMMON_FIELD_NAMES = {"xmiID", "type"}

    def __init__(self):
        pass

    def serialize(
        self,
        sink: Union[IO, str, None],
        cas: Cas,
        pretty_print: bool = True,
        ensure_ascii: bool = False,
        type_system_mode: TypeSystemMode = TypeSystemMode.FULL,
    ) -> Union[str, None]:
        pass

    def _serialize_type(self, type_: Type):
        pass

    def _serialize_feature(self, json_type, feature: Feature):
        # If the feature name is a reserved name like `self`, then we added an
        # underscore to it before so Python can handle it. We now need to remove it.
        pass

    def _serialize_feature_structure(self, fs) -> dict:
        pass

    def _serialize_float_value(self, value) -> Union[float, str]:
        pass

    def _serialize_ref(self, fs) -> int:
        pass

    def _serialize_view(self, view: View):
        pass

    def _to_external_type_name(self, type_name: str):
        pass
