"""v5 versioned record schemas and lightweight required-field validation."""

from .annotation_v1 import ANNOTATION_V1
from .collection_event_v1 import COLLECTION_EVENT_V1
from .evidence_link_v1 import EVIDENCE_LINK_V1
from .evidence_v1 import EVIDENCE_V1
from .finding_v1 import FINDING_V1
from .search_query_v1 import SEARCH_QUERY_V1
from .target_manifest_v1 import TARGET_MANIFEST_V1
from .unknown_v1 import UNKNOWN_V1
from .verification_v1 import VERIFICATION_V1


VERSIONED_RECORD_SCHEMAS = {
    schema["schema_version"]: schema
    for schema in (
        ANNOTATION_V1,
        COLLECTION_EVENT_V1,
        EVIDENCE_LINK_V1,
        EVIDENCE_V1,
        FINDING_V1,
        SEARCH_QUERY_V1,
        TARGET_MANIFEST_V1,
        UNKNOWN_V1,
        VERIFICATION_V1,
    )
}


def missing_required_fields(record: dict, schema: dict) -> list[str]:
    return [field for field in schema["required"] if field not in record]


def validate_versioned_record(record: dict) -> None:
    schema_version = record.get("schema_version")
    schema = VERSIONED_RECORD_SCHEMAS.get(schema_version)
    if schema is None:
        return

    missing = missing_required_fields(record, schema)
    if missing:
        raise ValueError(
            f"{schema_version} record is missing required fields: {', '.join(missing)}"
        )

