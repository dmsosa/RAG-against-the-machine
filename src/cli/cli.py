import functools
import inspect
import sys
import time
from types import SimpleNamespace
from typing import Annotated, \
           Any, \
           Callable, \
           Literal, \
           cast, \
           get_args, \
           get_origin
from pydantic import ConfigDict, Field, ValidationError, validate_call
from src.exception import CliError
from src.indexer import Indexer


class ValidatedCli:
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
    CLI_CONFIG = ConfigDict(
        coerce_numbers_to_str=True,
        str_strip_whitespace=True,
        validate_default=True
    )

    @staticmethod
    def validated(fn: Callable[..., Any]) -> Callable[..., Any]:
        validated_fn = validate_call(config=ValidatedCli.CLI_CONFIG)(fn)
        signature = inspect.signature(fn)
        names = list(signature.parameters)

        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """Run ``func`` after validating its arguments."""
            try:
                return validated_fn(*args, **kwargs)
            except ValidationError as e:
                if e.title != fn.__qualname__:
                    raise
                raise CliError(e, names) from e

        params = [
            param.replace(
                annotation=ValidatedCli._help_type(param.annotation))
            for param in signature.parameters.values()
        ]
        setattr(wrapper, "__signature__",
                signature.replace(parameters=params))
        return cast(Callable[..., Any], wrapper)

    @staticmethod
    def _help_type(annotation: Any) -> Any:
        """The type Fire shows in ``--help`` for one parameter.

        Fire prints ``annotation.__qualname__``: ``Annotated`` is unwrapped
        to its real type, and a ``Literal`` (whose name is only
        ``Literal``) becomes an object named after its values
        (``auto | float32 | bfloat16``).

        Args:
            annotation: The parameter's annotation in the method.

        Returns:
            The annotation to show; only the help uses it, pydantic keeps
            validating with the original one.
        """
        if get_origin(annotation) is Annotated:
            annotation = get_args(annotation)[0]
        if get_origin(annotation) is Literal:
            values = " | ".join(str(v) for v in get_args(annotation))
            return SimpleNamespace(__qualname__=values)
        return annotation
    

class MainCli:
    @ValidatedCli.validated
    def index(
        self,
        max_chunk_size: Annotated[int, Field(gt=0, le=2000)] = 2000,
        raw_dir: Annotated[str, Field(min_length=1)] = "data/raw",
        index_dir: Annotated[str, Field(min_length=1)] = "data/processed",
        ) -> None:

        try:
            indexer = Indexer(
                max_chunk_size=max_chunk_size,
                raw_dir=raw_dir,
                index_dir=index_dir
            )
        except ValidationError as e:
            print(
                "An error ocurred while instantiating the Indexer:\n"
                f"{e}\nClosing the program gracefully..."
                )
            sys.exit(1)
        start = time.perf_counter()
        indexer.build_index()
