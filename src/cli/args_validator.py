from typing import Any


class ArgsValidator:
    """
    Validate call is a decorator that wraps a function and validate
    its arguments with the same validation engine as BaseModel.
    Since we only want to validate function arguments here, no
    BaseModel is used at all.

    But we have 2 methods here, one is a wrapper that runs
    the actual function from the CLI after doing validations

    It also caches any errors and differentiate between actual
    ValidationError coming from the validate_call or those
    that ocurred within the body of the actual function.
    In case of errors, removes
    any Annotated[] annotations to show them to the user
    in a cleaned way.
    """
    def __init__(self, component: type[Any]) -> None:
        self.component = component
        self.positional: set[str] = set()

    def check(self, argv: list[Any]) -> None:
        return argv
