from typing import NotRequired, Required, TypedDict


BlogDict = dict[str, str]

class BlogState(TypedDict):
    """State passed between LangGraph nodes.

    Notes:
    - Nodes return partial updates; keys are optional until populated.
    - We keep `blog` as a plain dict for JSON-serializable API responses.
    """

    topic: Required[str]
    current_language: NotRequired[str]
    blog: NotRequired[BlogDict]
