import argparse
import sys

from src.exception import CliError, \
    RagError, \
    UsageError
import fire
from src.cli import MainCli, \
            ArgsValidator


def init_argparse() -> argparse.Namespace:
    """Parser of the terminal code """
    parser = argparse.ArgumentParser(
        description="" \
        "RAG: Retrieval from vLLM repository to " \
        "answer questions related to it. "
    )
    parser.add_argument(
        "--chunk_size",
        default=200,
    )

    return parser.parse_args()

def main() -> None:
    args_validator = ArgsValidator(MainCli)
    try:
        args = args_validator.check(sys.argv[1:])
        fire.Fire(MainCli, command=args, name="RAG")
    except UsageError as e:
        print(e, file=sys.stderr)
        sys.exit(2)
    except CliError as e:
        print(e.describe(args_validator.positional), file=sys.stderr)
        sys.exit(1)
    except RagError as e:
        print(e, file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        raise e


if __name__ == "__main__":
    main()