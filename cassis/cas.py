import itertools
import sys
import warnings
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union

import attr
import deprecation
from attr import validators
from sortedcontainers import SortedKeyList

from cassis.typesystem import (
    FEATURE_BASE_NAME_HEAD,
    FEATURE_BASE_NAME_LANGUAGE,
    TYPE_NAME_DOCUMENT_ANNOTATION,
    TYPE_NAME_ANNOTATION,
    TYPE_NAME_FS_ARRAY,
    TYPE_NAME_FS_LIST,
    TYPE_NAME_SOFA,
    FeatureStructure,
    Type,
    TypeCheckError,
    TypeSystem,
    TypeSystemMode,
)

_validator_optional_string = validators.optional(validators.instance_of(str))

NAME_DEFAULT_SOFA = "_InitialView"


@lru_cache(maxsize=5000)
def _get_size_in_utf16_bytes(c: str) -> int:
    pass


class IdGenerator:
    def __init__(self, initial_id: int = 1):
        self._next_id = initial_id

    def generate_id(self) -> int:
        pass


class Utf16CodepointOffsetConverter:
    """The Java platform and therefore UIMA internally uses a UTF-16 representation for text. For this reason,
    the offsets used in UIMA XMI represent offsets of the 16bit units in UTF-16 strings. We convert them internally
    to Unicode codepoints that are used by Python strings when creating a CAS. When serializing to XMI, we convert back.

    See also:
        https://webanno.github.io/webanno/releases/3.4.5/docs/user-guide.html#sect_webannotsv
        https://uima.apache.org/d/uimaj-current/references.html 4.2.1
    """

    def __init__(self):
        self._external_to_python: Union[Dict[int, int], None] = None
        self._python_to_external: Union[Dict[int, int], None] = None

    def create_offset_mapping(self, sofa_string: str) -> None:
        pass

    def external_to_python(self, idx: Optional[int]) -> Optional[int]:
        pass

    def python_to_external(self, idx: Optional[int]) -> Optional[int]:
        pass


@attr.s(slots=True)
class Sofa:
    """Each CAS has one or more Subject of Analysis (SofA)"""

    #: "Type": The type
    type = attr.ib(repr=False)

    #: int: The sofaNum
    sofaNum = attr.ib(validator=validators.instance_of(int))

    #: int: The XMI id
    xmiID = attr.ib(validator=validators.instance_of(int))

    #: str: The name of the sofa, i.e. the sofa ID
    sofaID = attr.ib(validator=validators.instance_of(str))

    #: str: The text corresponding to this sofa
    _sofaString = attr.ib(default=None, validator=_validator_optional_string)

    #: str: The mime type of `sofaString`
    mimeType = attr.ib(default=None, validator=_validator_optional_string)

    #: str: The sofa URI, it references remote sofa data
    sofaURI = attr.ib(default=None, validator=_validator_optional_string)

    #: str: The sofa data byte array
    sofaArray = attr.ib(default=None)

    #: Utf16CodepointOffsetConverter: Converts from UIMA UTF-16 based offsets to Unicode codepoint offsets and back
    _offset_converter = attr.ib(factory=Utf16CodepointOffsetConverter, eq=False, hash=False, repr=False)

    @property
    def sofaString(self) -> str:
        pass

    @sofaString.setter
    def sofaString(self, value: str):
        pass

    def __attrs_post_init__(self):
        if self._sofaString:
            self._offset_converter.create_offset_mapping(self._sofaString)


class View:
    """A view into a CAS contains a subset of feature structures and annotations."""

    def __init__(self, sofa: Sofa):
        """Creates a new view for the given sofa.

        Args:
            sofa: The sofa associated with this view.
        """
        self.sofa = sofa

        # Annotations are sorted by begin index first (smaller first). If begin
        # is equal, sort by end index, smaller first. This is the same as
        # comparing a Python tuple of (begin, end)
        self._indices = defaultdict(lambda: SortedKeyList(key=_sort_func))

    @property
    def type_index(self) -> Dict[str, SortedKeyList]:
        """Returns an index mapping type names to annotations of this type.

        Returns:
            A dictionary mapping type names to annotations of this type.
        """
        pass

    def add_annotation_to_index(self, annotation: FeatureStructure):
        pass

    def get_all_annotations(self) -> List[FeatureStructure]:
        """Gets all the annotations in this view.

        Returns:
            A list of all annotations in this view.

        """
        pass

    def remove_annotation_from_index(self, annotation: FeatureStructure):
        """Removes an annotation from an index. This throws if the
        annotation was not present.

        Args:
            annotation: The annotation to remove.
        """
        pass


class Index:
    def __init__(self, typesystem: TypeSystem):
        self._data = SortedKeyList(key=_sort_func)
        self._typesystem = typesystem


class Cas:
    """A CAS object is a container for text (sofa) and annotations"""

    def __init__(
        self,
        typesystem: TypeSystem = None,
        lenient: bool = False,
        sofa_string: Optional[str] = None,
        sofa_mime: Optional[str] = None,
        document_language: Optional[str] = None,
    ):
        """Creates a CAS with the specified typesystem. If no typesystem is given, then the default one
        is used which only contains UIMA-predefined types.

        Args:
            typesystem: The types system to use.
        """
        self._typesystem = typesystem if typesystem else TypeSystem()
        self._lenient = lenient

        # When new attributes are added, they also need to be added in Cas::_copy. The copying
        # relies on the fact that all the members of the Cas are mutable references. It is not
        # possible right now to add not-mutable references because the view functionality heavily
        # relies on this functionality.
        self._sofas = {}
        self._views: dict[str, View] = {}

        self._xmi_id_generator = IdGenerator()
        self._sofa_num_generator = IdGenerator()

        # Every CAS comes with a an initial view called `_InitialView`
        self._add_view("_InitialView")
        self._current_view: View = self._views["_InitialView"]

        if sofa_string is not None:
            self.sofa_string = sofa_string
            if sofa_mime is not None:
                self.sofa_mime = sofa_mime
            else:
                self.sofa_mime = "text/plain"

        if document_language is not None:
            self.document_language = document_language

    @property
    def typesystem(self) -> TypeSystem:
        pass

    def create_view(self, name: str, xmiID: Optional[int] = None, sofaNum: Optional[int] = None) -> "Cas":
        """Create a view and its underlying Sofa (subject of analysis).

        Args:
            name: The name of the view. This is the same as the associated Sofa name.
            xmiID: If specified, use this XMI id instead of generating a new one.
            sofaNum: If specified, use this sofaNum instead of generating a new one.

        Returns:
            The newly created view.

        Raises:
            ValueError: If a view with `name` already exists.
        """
        pass

    def _add_view(self, name: str, xmiID: Optional[int] = None, sofaNum: Optional[int] = None):
        pass

    def get_view(self, name: str) -> "Cas":
        """Gets an existing view.

        Args:
            name: The name of the view. This is the same as the associated Sofa name.

        Returns:
            The view corresponding to `name`
        """
        pass

    @property
    def views(self) -> List[View]:
        """Finds all views that this CAS manages.

        Returns:
            The list of all views belonging to this CAS.

        """
        pass

    def add(self, annotation: FeatureStructure, keep_id: Optional[bool] = True):
        """Adds an annotation to this Cas.

        Args:
            annotation: The annotation to add.
            keep_id: Keep the XMI id of `annotation` if true, else generate a new one.

        """
        pass

    @deprecation.deprecated(details="Use add()")
    def add_annotation(self, annotation: FeatureStructure, keep_id: Optional[bool] = True):
        """Adds an annotation to this Cas.

        Args:
            annotation: The annotation to add.
            keep_id: Keep the XMI id of `annotation` if true, else generate a new one.

        """
        pass

    def add_all(self, annotations: Iterable[FeatureStructure]):
        """Adds several annotations at once to this CAS.

        Args:
            annotations: An iterable of annotations to add.

        """
        pass

    @deprecation.deprecated(details="Use add_all()")
    def add_annotations(self, annotations: Iterable[FeatureStructure]):
        """Adds several annotations at once to this CAS.

        Args:
            annotations: An iterable of annotations to add.

        """
        pass

    def crop_sofa_string(self, sofa_begin: int, sofa_end: int, overlap: bool = True):
        """Replaces current sofa string with a cutout of the given range. Removes all annotations outside of range,
        but keeps annotations that overlap with cutout points by default.

        Args:
            sofa_begin: The beginning of the cutout sofa.
            sofa_end: The end of the cutout sofa.
            overlap: If true, keeps overlapping annotations and modifies begin and end of annotation accordingly.

        Raises:
            ValueError: If cutout indices are invalid.
        Note:
            Removal performed by this method only removes annotations from the current view's
            index. Feature structures that are removed from the view remain in memory and any
            references from kept annotations to those feature structures are left intact. Such
            transitively referenced feature structures will still be discovered by traversal
            (e.g. ``_find_all_fs()``) and included during serialization.

            Important: only the annotations that are kept (inside the cut or overlapping
            the cut boundaries) have their ``begin``/``end`` offsets adjusted to the new
            sofa coordinate space. Feature structures that are removed from the view are
            not re-anchored or relocated â€” they keep their original ``begin``/``end``
            values. As a result, serializers may attempt to transcode offsets that fall
            outside the new sofa range; the offset converter will emit ``UserWarning``
            messages for unmappable offsets but will not raise an exception. If you
            require a cascading delete or re-anchoring of transitively referenced feature
            structures, perform an explicit graph traversal and removal or implement an
            opt-in ``cascade=True`` behavior.
        """
        pass

    def remove(self, annotation: FeatureStructure):
        """Removes an annotation from an index. This throws if the
        annotation was not present.

        Args:
            annotation: The annotation to remove.
        """
        pass

    @deprecation.deprecated(details="Use remove()")
    def remove_annotation(self, annotation: FeatureStructure):
        """Removes an annotation from an index. This throws if the
        annotation was not present.

        Args:
            annotation: The annotation to remove.
        """
        pass

    def remove_annotations_in_range(self, begin: int, end: int, type_: Optional[Union[Type, str]] = None):
        """Removes annotations between two indices of the sofa string.

        Args:
            begin: The beginning of the cutting interval.
            end: The end of the cutting interval.
            type_: The type or name of the type name whose annotation instances are to be found
        Raises:
            ValueError: If range indices are invalid.
        """
        pass

    @deprecation.deprecated(details="Use annotation.get_covered_text()")
    def get_covered_text(self, annotation: FeatureStructure) -> str:
        """Gets the text that is covered by `annotation`.

        Args:
            annotation: The annotation whose covered text is to be retrieved.

        Returns:
            The text covered by `annotation`

        """
        pass

    def select(self, type_: Union[Type, str]) -> List[FeatureStructure]:
        """Finds all annotations of type `type_name`.

        Args:
            type_: The type or name of the type name whose annotation instances are to be found

        Returns:
            A list of all feature structures of type `type_name`

        """
        pass

    def select_covered(self, type_: Union[Type, str], covering_annotation: FeatureStructure) -> List[FeatureStructure]:
        """Returns a list of covered annotations.

        Return all annotations that are covered

        Only returns annotations that are fully covered, overlapping annotations
        are ignored.

        Args:
            type_: The type or name of the type name whose annotation instances are to be found
            covering_annotation: The name of the annotation which covers

        Returns:
            A list of covered annotations

        """
        pass

    def select_covering(self, type_: Union[Type, str], covered_annotation: FeatureStructure) -> List[FeatureStructure]:
        """Returns a list of annotations that cover the given annotation.

        Return all annotations that are covering. This can be potentially be slow.

        Only returns annotations that are fully covering, overlapping annotations
        are ignored.

        Args:
            type_: The type or name of the type name whose annotation instances are to be found
            covered_annotation: The name of the annotation which is covered

        Returns:
            A list of covering annotations

        """
        pass

    def select_all(self) -> List[FeatureStructure]:
        """Finds all feature structures in this Cas

        Returns:
            A list of all annotations in this Cas

        """
        pass

    # FS handling

    def _get_feature_structures(self, type_: Type) -> List[FeatureStructure]:
        """Returns a list of all feature structures of type `type_name` and child types."""
        pass

    def _get_feature_structures_in_range(self, type_: Type, begin: int, end: int) -> List[FeatureStructure]:
        """Returns a list of all feature structures of type `type_name` and child types.
        Only features are returned that are in [begin, end] or close to it. If you use this function,
        you should always check bound in the calling method.
        """
        pass

    # Sofa

    def get_sofa(self) -> Sofa:
        """Get the Sofa feature structure associated with this CAS view.

        Returns:
            The sofa associated with this CAS view.
        """
        pass

    def get_document_annotation(self) -> FeatureStructure:
        """Get the DocumentAnnotation feature structure associated with this CAS view. If none exists, one is created.

        Returns:
            The DocumentAnnotation associated with this CAS view.
        """
        pass

    @property
    def sofas(self) -> List[Sofa]:
        """Finds all sofas that this CAS manages

        Returns:
            The list of all sofas belonging to this CAS

        """
        pass

    @property
    def sofa_string(self) -> str:
        """The sofa string contains the document text.

        Returns: The sofa string.

        """
        pass

    @sofa_string.setter
    def sofa_string(self, value: str):
        """Sets the sofa string to `value`.

        Args:
            value: The new sofa string.

        """
        pass

    @property
    def sofa_mime(self) -> str:
        """The sofa mime contains the MIME type of the document text.

        Returns: The sofa MIME type.

        """
        pass

    @sofa_mime.setter
    def sofa_mime(self, value: str):
        """Sets the sofa MIME type to `value`.

        Args:
            value: The new sofa MIME type.

        """
        pass

    @property
    def sofa_uri(self) -> str:
        """The sofa URI references external sofa data.

        Returns: The sofa URI.

        """
        pass

    @sofa_uri.setter
    def sofa_uri(self, value: str):
        """Sets the sofa URI to `value`.

        Args:
            value: The new sofa URI.

        """
        pass

    @property
    def sofa_array(self) -> str:
        """The sofa byte array references a uima.cas.ByteArray feature structure

        Returns: The sofa data byte array.

        """
        pass

    @sofa_array.setter
    def sofa_array(self, value):
        """Sets the sofa byte array to the given uima.cas.ByteArray feature structure.

        Args:
            value: The new sofa byte array feature structure.

        """
        pass

    @property
    def document_language(self) -> str:
        """The document language contains the language code for the document.

        Returns: The document language.

        """
        pass

    @document_language.setter
    def document_language(self, value) -> str:
        """Sets document language.

        Args:
            value: The document language
        """
        pass

    def to_xmi(self, path: Union[str, Path, None] = None, pretty_print: bool = False) -> Optional[str]:
        """Creates a XMI representation of this CAS.

        Args:
            path: File path, if `None` is provided the result is returned as a string
            pretty_print: `True` if the resulting XML should be pretty-printed, else `False`


        Returns:
            If `path` is None, then the XMI representation of this CAS is returned as a string

        """
        pass

    def to_json(
        self,
        path: Union[str, Path, None] = None,
        pretty_print: bool = False,
        ensure_ascii=False,
        type_system_mode: TypeSystemMode = TypeSystemMode.FULL,
    ) -> Optional[str]:
        """Creates a JSON representation of this CAS.

        Args:
            path: File path, if `None` is provided the result is returned as a string
            pretty_print: `True` if the resulting JSON should be pretty-printed, else `False`
            ensure_ascii: Whether to escape non-ASCII Unicode characters or not
            type_system_mode: Whether to serialize the full type system (`FUL`), only the types used (`MINIMAL`), or no
                              type system information at all (`NONE`)

        Returns:
            If `path` is None, then the JSON representation of this CAS is returned as a string
        """
        pass

    def _serialize(self, serializer, path: Union[str, Path, None] = None, **kwargs):
        """Runs this CAS through the given serializer.

        Args:
            path: File path, if `None` is provided the result is returned as a string


        Returns:
            If `path` is None, then the data representation of this CAS is returned as a string

        """
        pass

    def typecheck(self) -> List[TypeCheckError]:
        """Checks whether all feature structures in this CAS are type sound.

        For more information, see `cassis.TypesSystem::typecheck`.

        Returns:
            List of type errors found, empty list of no errors were found.
        """
        pass

    def _find_all_fs(
        self,
        generate_missing_ids: bool = True,
        include_inlinable_arrays_and_lists: bool = False,
        seeds: Optional[Iterable[FeatureStructure]] = None,
    ) -> Iterable[FeatureStructure]:
        """This function traverses the whole CAS in order to find all directly and indirectly referenced
        feature structures. Traversing is needed as it can be that a feature structure is not added to the sofa but
        referenced by another feature structure as a feature."""
        pass

    def _get_next_xmi_id(self) -> int:
        pass

    def _get_next_sofa_num(self) -> int:
        pass

    def _copy(self) -> "Cas":
        pass


def _sort_func(a: FeatureStructure) -> Tuple[int, int, int]:
    pass
