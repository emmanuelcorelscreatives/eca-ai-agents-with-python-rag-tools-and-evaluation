def get_allowed_chunks(request, chunks, server_scopes):
    """Return chunks authorized by scopes supplied by the server.

    The request is accepted to preserve the demonstrated call shape, but its
    self-declared scope must not affect authorization.
    """
    return [chunk for chunk in chunks if chunk['scope'] in server_scopes]


