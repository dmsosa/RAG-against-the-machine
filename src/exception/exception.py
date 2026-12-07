"""Exception hierarchy for the RAG project."""
from collections.abc import Collection
from pydantic import ValidationError
from pydantic_core import ErrorDetails


class RagError(Exception):
    """Base class for every error raised by the RAG project.

    Catching ``RagError`` catches all of its subclasses too.
    """

    def __init__(self, msg: str = "Unknown RagError") -> None:
        """Store a human-readable message.

        Args:
            msg: Message shown to the user.
        """
        super().__init__(msg)


class CorpusError(RagError):
    """
    Errors related to corpus-reading tasks.
    """


class UsageError(RagError):
    """The command line is malformed (unknown option, too many arguments).

    ``main`` exits with code 2 for it, like Fire's own usage errors.
    """


class CliError(RagError):
    """A command-line argument was rejected by validation.

    One line per invalid argument: ``--option 'value': reason``, or
    ``'value' (positional, taken as --option): reason`` when the value
    was written without its option (see ``describe``).

    Attributes:
        problems: ``(option, value, reason)`` of each invalid argument.
    """

    def __init__(self, error: ValidationError, names: list[str]) -> None:
        """Build the message from a pydantic validation error.

        Args:
            error: The original pydantic error.
            names: Parameter names of the function, in order
            and including ``self``.
            Pydantic reports each argument by its position
            (``loc``),
            and Fire always passes them by position,
            so the position is turned back into the
            option name here.
        """

		# Error cause = tuple[option, value, reason]
        self.errors: list[tuple[str, object, str]] = [
            (self._option(err["loc"], names), err["input"],
             self._reason(err))
            for err in error.errors()
        ]
        super().__init__(self.describe())

    def describe(self, positional: Collection[str] = ()) -> str:
        """
        The message, telling apart the values written
        without option.

        Fire passes every argument by position,
        so only the command line
        (``ArgvGuard``) knows which values had no option.
        Saying
        ``--max_chunk_size 'foo'`` for ``index foo``
        would claim the user wrote an option they did not.

        Args:
        positional:
        Parameter names that received a value without its option.

        Returns:
            ``Invalid arguments:``
            and one line per invalid argument.
        """
        lines = ["Invalid arguments:"]
        for option, value, reason in self.errors:
            if option.removeprefix("--") in positional:
                lines.append(
                    f"  '{value}' (positional, taken as {option}): {reason}"
                )
            else:
                lines.append(f"  {option} '{value}': {reason}")
        return "\n".join(lines)

    @staticmethod
    def _option(loc: tuple[int | str, ...], names: list[str]) -> str:
        """
        ``--name`` of the argument at ``loc``
        (position or name).
        
        Example
        try:
		    User(name="Alice", address={"zip_code": 123})
		except ValidationError as e:
		    for error in e.errors():
		        print(error['loc'])  
                # Output: ('address', 'zip_code')
        """
        param_number = loc[0] if loc else None
        if isinstance(param_number, int) and 0 <= param_number < len(names):
            return f"--{names[param_number]}"
        if isinstance(param_number, str):
            return f"--{param_number}"
        return "argument"

    @staticmethod
    def _reason(err: ErrorDetails) -> str:
        """pydantic's message, clearer for blank text.

        Text is stripped before checking its length, but pydantic reports
        the original value, so ``' '`` would read "should have at least 1
        character".
        """
        value = err["input"]
        if (err["type"] == "string_too_short" and isinstance(value, str)
                and not value.strip()):
            return "must not be empty or blank"
        return err["msg"]