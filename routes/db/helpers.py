from bson.dbref import DBRef
import uuid


def get_id_from_dbref(obj, ref_field_name):
    ref_value = obj._data.get(ref_field_name)
    if isinstance(ref_value, DBRef):
        return str(ref_value.id)
    # Handle cases where the ref_value might already be an ID (e.g., UUID) or None
    if isinstance(ref_value, uuid.UUID):
        return str(ref_value)
    if ref_value is None:
        return None
    # Fallback if it's some other direct ID representation (should be rare for DBRef fields)
    return str(ref_value)
