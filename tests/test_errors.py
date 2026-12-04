import pytest

from objcatalog.errors import (
    CatalogError,
    CorruptedFileError,
    DuplicateIdError,
    InvalidItemError,
    ItemNotFoundError,
    UnsupportedVersionError,
)

ERRORS = [
    InvalidItemError,
    DuplicateIdError,
    ItemNotFoundError,
    UnsupportedVersionError,
    CorruptedFileError,
]


def test_catalog_error_is_exception():
    assert issubclass(CatalogError, Exception)


@pytest.mark.parametrize("error", ERRORS)
def test_error_is_catalog_error(error):
    assert issubclass(error, CatalogError)


@pytest.mark.parametrize("error", ERRORS)
def test_error_is_caught_by_catalog_error(error):
    with pytest.raises(CatalogError):
        raise error("сообщение")


@pytest.mark.parametrize("error", ERRORS)
def test_error_keeps_message(error):
    assert str(error("сообщение")) == "сообщение"


@pytest.mark.parametrize("error", ERRORS)
def test_error_has_default_message(error):
    assert str(error())


def test_errors_are_distinct():
    for error in ERRORS:
        others = [other for other in ERRORS if other is not error]
        assert not any(issubclass(error, other) for other in others)

