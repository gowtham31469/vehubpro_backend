"""Safe copying of DRF ``request.data``."""

from __future__ import annotations

from django.http import QueryDict


def copy_request_data(data):
    """
    Return a mutable, *shallow* copy of ``request.data`` that views can edit
    (e.g. pop "tenant") before handing it to a serializer.

    Don't use ``request.data.copy()`` for this: on a multipart request,
    QueryDict.copy() deep-copies every value — including uploaded files. Files
    over FILE_UPLOAD_MAX_MEMORY_SIZE (2.5 MB, i.e. most phone photos) are
    TemporaryUploadedFile objects wrapping an open temp file, which can't be
    deep-copied, so the request crashed with
    "TypeError: cannot pickle 'BufferedRandom' instances" (a bare 500).
    Small desktop uploads stay in memory and copy fine, which is why only
    mobile uploads broke.

    The copy here keeps the same key -> [values] structure (getlist() still
    works for repeated keys like photo_files / key_features) but shares the
    file objects instead of duplicating them.
    """
    if isinstance(data, QueryDict):
        copied = QueryDict(mutable=True)
        for key, values in data.lists():
            copied.setlist(key, list(values))
        return copied
    # JSON bodies arrive as a plain dict — a shallow copy is all .copy() did anyway.
    return dict(data)
