ARGS ?=

# On 42 computers the home is too small for torch and the model, so the
# virtualenv, the uv cache and the Hugging Face cache go to sgoinfre (shared
# by every computer of the campus). Exported for every rule, so `uv run`
# also finds the venv there. Elsewhere (no sgoinfre) nothing changes.
# Variables already set in the environment win. Other folder: STORE=/path
STORE ?= $(if $(USER),$(wildcard /sgoinfre/students/$(USER)))


ifneq ($(STORE),)
export UV_PROJECT_ENVIRONMENT ?= $(STORE)/rag-venv
export UV_CACHE_DIR           ?= $(STORE)/uv-cache
export HF_HOME                ?= $(STORE)/hf
endif


all: install


install:
	uv sync
	@echo "Environment set by uv. Ready to run the program."
	@if [ -n "$(STORE)" ]; then echo "venv: $(UV_PROJECT_ENVIRONMENT)"; fi

run:
	uv run python -m src $(ARGS)

debug:
	uv run python -m pdb -m src $(ARGS)

lint:
	uv run -m flake8 . && uv run -m mypy \
	--warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs \
	.

lint-strict:
	uv run -m flake8 . && uv run -m mypy --strict .


# Same pipeline on the real exercise data (data/), mimicking the moulinette:
# k=10 and max_chunk_size=2000. The corpus is indexed once and then
# search_dataset + evaluate run twice, for the docs and the code datasets.
BASE_DATA     := data
BASE_INDEX    := $(BASE_DATA)/processed
BASE_OUTPUT   := $(BASE_DATA)/output
BASE_DATASETS := dataset_docs_public.json dataset_code_public.json
BASE_K        := 10
BASE_CHUNK    := 2000
INDEX_FULL	  := 1

run_index:
	@start=$$(date +%s%N); \
	uv run -m src index --raw_dir $(BASE_DATA)/raw --index_dir $(BASE_INDEX) \
		--max_chunk_size $(BASE_CHUNK) $(INDEX_FULL) || exit 1; \
	ms=$$(( ($$(date +%s%N) - start) / 1000000 )); \
	echo "===== Indexing ($(if $(INDEX_FULL),full,incremental)):" \
		"$$(LC_ALL=C awk "BEGIN {printf \"%.1f\", $$ms / 1000}") s" \
		"(limit $(INDEX_LIMIT) s)"; \
	if [ $$ms -le $$(( $(INDEX_LIMIT) * 1000 )) ]; then $(PASS); \
	else $(FAIL); exit 1; fi