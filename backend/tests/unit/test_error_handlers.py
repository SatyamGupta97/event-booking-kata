"""Guards the DomainError -> HTTP mapping against forgotten entries."""
import importlib
import pkgutil

import app
from app.api.error_handlers import DOMAIN_ERROR_RESPONSES
from app.domain.errors import DomainError


def import_every_app_module() -> None:
    # A subclass only exists once its module is imported, so load all of `app`
    # rather than trusting whatever earlier tests happened to import.
    for module in pkgutil.walk_packages(app.__path__, prefix="app."):
        importlib.import_module(module.name)


def all_subclasses(cls: type) -> set[type]:
    # __subclasses__() only lists direct children; recurse for grandchildren.
    direct = set(cls.__subclasses__())
    return direct.union(*(all_subclasses(child) for child in direct))


def test_every_domain_error_has_an_http_response_mapping():
    import_every_app_module()

    # Compare the classes themselves, not names: two modules may reuse a name.
    unmapped = all_subclasses(DomainError) - DOMAIN_ERROR_RESPONSES.keys()

    assert not unmapped, (
        f"Add to DOMAIN_ERROR_RESPONSES: {sorted(e.__qualname__ for e in unmapped)}"
    )
