import csv
import math
import re
import struct
from collections import defaultdict
from functools import cmp_to_key
from io import IOBase, StringIO
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

from cassis import Cas
from cassis.typesystem import (
    FEATURE_BASE_NAME_BEGIN,
    FEATURE_BASE_NAME_END,
    FEATURE_BASE_NAME_HEAD,
    FEATURE_BASE_NAME_SOFA,
    FEATURE_BASE_NAME_TAIL,
    TYPE_NAME_ANNOTATION,
    TYPE_NAME_BOOLEAN_ARRAY,
    TYPE_NAME_BYTE_ARRAY,
    TYPE_NAME_DOUBLE_ARRAY,
    TYPE_NAME_FLOAT_ARRAY,
    TYPE_NAME_FS_ARRAY,
    TYPE_NAME_INTEGER_ARRAY,
    TYPE_NAME_LONG_ARRAY,
    TYPE_NAME_SHORT_ARRAY,
    TYPE_NAME_STRING_ARRAY,
    FeatureStructure,
    Type,
    is_array,
    is_list,
)

_EXCLUDED_FEATURES = {FEATURE_BASE_NAME_SOFA, FEATURE_BASE_NAME_BEGIN, FEATURE_BASE_NAME_END}
_NULL_VALUE = "<NULL>"
_ESCAPE_TRANSLATION = str.maketrans(
    {
        "\t": "\\t",
        "\n": "\\n",
        "\r": "\\r",
        "[": "\\[",
        "]": "\\]",
        ",": "\\,",
        "\\": "\\\\",
    }
)


def cas_to_comparable_text(
    cas: Cas,
    out: Optional[IOBase] = None,
    seeds: Optional[Iterable[FeatureStructure]] = None,
    mark_indexed: bool = True,
    covered_text: bool = True,
    exclude_types: Optional[Iterable[str]] = None,
) -> Optional[str]:
    pass


def _cas_to_comparable_text(
    cas: Cas,
    out: Optional[IOBase] = None,
    seeds: Optional[Iterable[FeatureStructure]] = None,
    mark_indexed: bool = True,
    covered_text: bool = True,
    exclude_types: Optional[Iterable[str]] = None,
    mark_view: bool = True,
    indexed_column: bool = False,
    treat_empty_strings_as_null: bool = False,
    max_length_covered_text: int = 30,
    sort_annotations_in_multi_valued_features: bool = True,
    unique_anchors: bool = True,
    exclude_feature_patterns: Optional[Iterable[str]] = None,
    exclude_type_patterns: Optional[Iterable[str]] = None,
    null_value: str = _NULL_VALUE,
    anchor_column: bool = True,
    type_section_header: bool = True,
    anchor_feature_hash: bool = False,
) -> Optional[str]:
    pass


def _render_header(
    type_: Type,
    covered_text: bool = True,
    indexed_column: bool = False,
    exclude_feature_patterns: Optional[Iterable[str]] = None,
    anchor_column: bool = True,
) -> List[str]:
    pass


def _render_feature_structure(
    type_: Type,
    fs: FeatureStructure,
    fs_id_to_anchor: Dict[int, str],
    indexed_feature_structure_ids: Set[int],
    indexed_column: bool = False,
    max_covered_text: int = 30,
    sort_annotations_in_multi_valued_features: bool = True,
    exclude_feature_patterns: Optional[Iterable[str]] = None,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
    anchor_column: bool = True,
) -> List[str]:
    pass


def _render_feature_value(
    feature_value: Any,
    fs_id_to_anchor: Dict[int, str],
    sort_annotations_in_multi_valued_features: bool = True,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
) -> str:
    pass


def _get_indexed_feature_structures(cas: Cas) -> Iterable[FeatureStructure]:
    pass


def _group_feature_structures_by_type(
    feature_structures: Iterable[FeatureStructure],
) -> Dict[str, Iterable[FeatureStructure]]:
    pass


def _generate_anchors(
    cas: Cas,
    types_sorted: Iterable[str],
    all_feature_structures_by_type: Dict[str, Iterable[FeatureStructure]],
    indexed_feature_structure_ids: Set[int],
    unique_anchors: bool = True,
    mark_indexed: bool = True,
    mark_view: bool = True,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
    exclude_feature_patterns: Optional[Iterable[str]] = None,
    anchor_feature_hash: bool = False,
) -> Dict[int, str]:
    pass


def _include_offsets(type_name: str, exclude_feature_patterns: List[str]) -> bool:
    """Mirrors CasToComparableText_new.java includeOffsets(): offsets are omitted from the anchor
    when both begin and end for the given type are in the exclude patterns."""
    pass


def _generate_anchor(
    fs: FeatureStructure,
    add_index_mark: bool,
    mark_view: bool = True,
    include_offsets: bool = True,
) -> str:
    pass


def _is_primitive_value(value: Any) -> bool:
    pass


def _is_array_fs(fs: Any) -> bool:
    pass


def _is_multi_valued_feature_structure(fs: Any) -> bool:
    pass


def _is_annotation_fs(fs: FeatureStructure) -> bool:
    pass


def _compare_fs(
    type_: Type,
    a: FeatureStructure,
    b: FeatureStructure,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
) -> int:
    pass


def _feature_structure_hash(
    type_: Type,
    fs: FeatureStructure,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
) -> int:
    pass


def _compute_array_content_hash(
    type_name: str,
    elements: List[Any],
    hash_: int,
    treat_empty_strings_as_null: bool,
    null_value: str,
) -> int:
    # Mirrors CasToComparableText_new.java featureHash() array handling.
    # String arrays use a running-hash accumulation; all other primitive arrays use Arrays.hashCode().
    pass


def _matches_any_pattern(value: str, patterns: Iterable[str]) -> bool:
    pass


def _list_features(type_: Type, exclude_feature_patterns: Optional[Iterable[str]] = None) -> List[Any]:
    pass


def _compare_rendered_rows(
    type_: Type,
    a: Tuple[FeatureStructure, List[str]],
    b: Tuple[FeatureStructure, List[str]],
    anchor_column: bool = True,
) -> int:
    pass


def _escape(value: str) -> str:
    pass


def _abbreviate_middle(value: str, middle: str, max_length: int) -> str:
    pass


def _render_string_value(value: Optional[str], treat_empty_strings_as_null: bool, null_value: str) -> str:
    pass


def _primitive_to_java_string(value: Any) -> str:
    pass


def _render_primitive_value(value: Any, treat_empty_strings_as_null: bool, null_value: str) -> str:
    pass


def _render_multi_valued_feature_structure(
    fs: FeatureStructure,
    fs_id_to_anchor: Dict[int, str],
    sort_annotations_in_multi_valued_features: bool = True,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
) -> str:
    pass


def _render_sequence(
    values: Iterable[Any],
    fs_id_to_anchor: Dict[int, str],
    sort_annotations_in_multi_valued_features: bool = True,
    treat_empty_strings_as_null: bool = False,
    null_value: str = _NULL_VALUE,
) -> str:
    pass


def _multi_valued_feature_structure_to_list(fs: Optional[FeatureStructure]) -> Optional[List[Any]]:
    pass


def _java_string_hash(value: str) -> int:
    pass


def _java_arrays_hash(elements: List[Any], element_hash_fn: Callable[[Any], int]) -> int:
    """Equivalent to Java Arrays.hashCode() for primitive arrays."""
    pass


def _java_long_hash(value: int) -> int:
    pass


def _java_float_hash(value: float) -> int:
    pass


def _java_double_hash(value: float) -> int:
    pass


def _to_java_int(value: int) -> int:
    pass


def _bool_to_java_string(value: bool) -> str:
    pass


def covered_by(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if span X (x_begin,x_end) is covered by span Y (y_begin,y_end).

    Equivalent to: y_begin <= x_begin and x_end <= y_end
    """
    pass


def covering(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if span X covers span Y.

    Equivalent to: x_begin <= y_begin and y_end <= x_end
    """
    pass


def colocated(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if spans X and Y have identical begin and end."""
    pass


def overlapping(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if spans X and Y overlap in any way.

    Matches the original semantics: intersection non-empty. Zero-width spans count
    as overlapping if their begin equals the other's begin or end.
    """
    pass


def overlapping_at_begin(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if X starts before Y and overlaps Y on the left."""
    pass


def overlapping_at_end(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if X overlaps Y on the right (starts inside Y and ends after Y)."""
    pass


def following(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if X starts at or after Y ends."""
    pass


def preceding(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if X ends before or at the position Y starts."""
    pass


def beginning_with(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if X and Y begin at the same position."""
    pass


def ending_with(x_begin: int, x_end: int, y_begin: int, y_end: int) -> bool:
    """Return True if X and Y end at the same position."""
    pass
