"""OpenAPI schema and interactive documentation (Phase 2 design, section 1.5)."""

from django.http import HttpResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import JSONOpenAPIRenderer, JSONRenderer
from rest_framework.schemas import get_schema_view
from rest_framework.schemas.openapi import SchemaGenerator


def _json(description, example):
    return {"description": description, "content": {"application/json": {"example": example}}}


_DENIED = _json("Not signed in, or the CSRF token is missing or wrong.", {"detail": "Authentication credentials were not provided."})
_SESSION = _json("The current session.", {"authenticated": True, "user": {"id": 1, "username": "editor"}})
_CSRF_HEADER = [{"name": "X-CSRFToken", "in": "header", "required": True, "schema": {"type": "string"},
                 "description": "Value of the csrftoken cookie, read again after sign-in."}]

# The browser session endpoints are plain Django views, so DRF's generator does not see them.
# They are described here so that the OpenAPI page lists every endpoint (QC review, Phase 4).
SESSION_PATHS = {
    "/api/v1/auth/csrf/": {"get": {
        "operationId": "getCsrfCookie", "tags": ["auth"],
        "description": "Sets the csrftoken cookie. Call before signing in.",
        "responses": {"200": _json("Cookie set.", {"ok": True})}}},
    "/api/v1/auth/login/": {"post": {
        "operationId": "login", "tags": ["auth"],
        "description": "Signs in with a username and password and starts a session cookie.",
        "parameters": _CSRF_HEADER,
        "requestBody": {"required": True, "content": {"application/json": {"schema": {
            "type": "object", "required": ["username", "password"], "additionalProperties": False,
            "properties": {"username": {"type": "string"}, "password": {"type": "string", "format": "password"}}}}}},
        "responses": {
            "200": _SESSION,
            "400": _json("Wrong username or password, or missing fields.", {"detail": "Invalid username or password."}),
            "403": _DENIED,
            "415": _json("The body is not JSON.", {"detail": "Expected application/json."}),
            "429": _json("Too many failed attempts from this client.", {"detail": "Too many login attempts. Try again later."}),
            "503": _json("Sign-in is temporarily unavailable.", {"detail": "Login is temporarily unavailable."})}}},
    "/api/v1/auth/session/": {"get": {
        "operationId": "getSession", "tags": ["auth"], "description": "Returns whether the browser is signed in.",
        "responses": {"200": _SESSION}}},
    "/api/v1/auth/logout/": {"post": {
        "operationId": "logout", "tags": ["auth"], "description": "Ends the session.",
        "parameters": _CSRF_HEADER,
        "responses": {"200": _json("Signed out.", {"authenticated": False, "user": None}), "403": _DENIED}}},
    "/api/v1/auth/context/": {"get": {
        "operationId": "getAccessContext", "tags": ["auth"],
        "description": "Role, accessible Departments and permissions of the signed-in user, used by the interface.",
        "responses": {"200": _json("Access context.", {
            "authenticated": True, "role": "EDITOR",
            "departments": [{"id": 2, "name": "Nicosia", "organisation": "cyprus-water", "writable": True}],
            "permissions": {"write_metadata": True, "manage_catalogs": False, "manage_api_keys": False, "manage_users": False}})}}},
    "/api/v1/auth/password/": {"post": {
        "operationId": "changePassword", "tags": ["auth"],
        "description": "Changes the signed-in user's own password; the session stays signed in.",
        "parameters": _CSRF_HEADER,
        "requestBody": {"required": True, "content": {"application/json": {"schema": {
            "type": "object", "required": ["current_password", "new_password"],
            "properties": {"current_password": {"type": "string", "format": "password"},
                           "new_password": {"type": "string", "format": "password", "minLength": 12}}}}}},
        "responses": {
            "200": _json("Password changed.", {"ok": True}),
            "400": _json("Wrong current password or a weak new password.", {"current_password": ["The current password is incorrect."]}),
            "403": _DENIED,
            "429": _json("Too many wrong current passwords.", {"detail": "Too many attempts. Try again later."})}}},
}


class PlatformSchemaGenerator(SchemaGenerator):
    def get_schema(self, request=None, public=False):
        schema = super().get_schema(request=request, public=public)
        if schema is not None:
            schema.setdefault("paths", {}).update(SESSION_PATHS)
        return schema

# The schema describes every endpoint, so only signed-in users can read it.
schema_view = get_schema_view(
    title="Sensor Metadata Management Platform API",
    version="1.0.0",
    description="Department-scoped metadata API. Sign in first; API keys use the X-API-Key header.",
    patterns=None,
    permission_classes=(IsAuthenticated,),
    generator_class=PlatformSchemaGenerator,
    # Swagger UI asks for the OpenAPI media type; ordinary clients ask for application/json (QC review, Phase 4).
    renderer_classes=(JSONOpenAPIRenderer, JSONRenderer),
)

SWAGGER_VERSION = "5.17.14"
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Sensor Metadata API</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@%(v)s/swagger-ui.css"></head>
<body><div id="ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@%(v)s/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url: "/api/v1/openapi.json", dom_id: "#ui", withCredentials: true});</script>
</body></html>"""


SIGN_IN_FIRST = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Sensor Metadata API</title></head>
<body><p>Sign in to the platform first, then open this page again.</p><p><a href="/">Go to sign-in</a></p></body></html>"""


@require_GET
@never_cache
def docs(request):
    # Like the schema it displays, the documentation page is for signed-in users only (QC review D16).
    if not request.user.is_authenticated:
        return HttpResponse(SIGN_IN_FIRST, status=401, content_type="text/html; charset=utf-8")
    return HttpResponse(PAGE % {"v": SWAGGER_VERSION}, content_type="text/html; charset=utf-8")
