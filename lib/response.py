from typing import Any, override

import orjson
from fastapi import Request
from fastapi.responses import ORJSONResponse, Response
from google.protobuf import json_format
from google.protobuf.message import Message


class MessageResponse(Response):
    _request: Request
    _media_type: str | None = None

    @property
    @override
    def media_type(self) -> str:
        accept = self._request.headers.get("accept")
        if not accept:
            pass
        elif accept.startswith("application/json"):
            return ORJSONResponse.media_type
        elif accept.startswith("application/protobuf"):
            return "application/protobuf"

        if self._media_type:
            return self._media_type

        raise ValueError

    def __init__(
        self, request: Request, content: Message, *, media_type_override: str | None = None, **kwargs: Any
    ) -> None:
        self._request = request
        self._media_type = media_type_override
        super().__init__(content, **kwargs)

    @override
    def render(self, content: Any) -> bytes:
        if not isinstance(content, Message):
            raise TypeError("Content must be a protobuf Message instance")

        match self.media_type:
            case ORJSONResponse.media_type:
                return orjson.dumps(json_format.MessageToDict(content))
            case "application/protobuf":
                return content.SerializeToString()
            case _:
                raise ValueError
