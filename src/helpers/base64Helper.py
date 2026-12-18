

from typing import BinaryIO
from pydantic import BaseModel


class base_64_helper(BaseModel):
    base_64_string: str
    file_name: str
    content_type: str
    


def convert_base64_to_file(base_64_helper: base_64_helper) -> BinaryIO:
    """Convert a base64 string to a file-like object."""
    import base64
    from io import BytesIO

    # Decode the base64 string
    file_bytes = base64.b64decode(base_64_helper.base_64_string)

    # Create a BytesIO object from the decoded bytes
    file_like_object = BytesIO(file_bytes)

    # Set the name and content type attributes
    file_like_object.name = base_64_helper.file_name
    file_like_object.content_type = base_64_helper.content_type

    return file_like_object