src_dir = pypika_tortoise
package = pypika-tortoise
py_warn = PYTHONDEVMODE=1
pytest_opts = -n auto --cov=$(src_dir) --cov-append --cov-branch --tb=native -q

# Targets prefixed with `_` run without `deps`, so they support offline use.

up:
	@uv lock --upgrade

deps:
	uv sync --reinstall-package $(package) --frozen --all-groups --all-extras $(options)

codeqc:
	uv run --frozen mypy
	uv run --frozen bandit -c pyproject.toml -r $(src_dir)
	uv run --frozen twine check dist/*

check: build _check
_check:
	uv run --frozen ruff format --check || (echo "Please run 'make style' to auto-fix style issues" && false)
	uv run --frozen ruff check
	$(MAKE) codeqc

test: deps _test
_test:
	$(py_warn) uv run --frozen pytest $(pytest_opts)

test_without_orjson:
	$(MAKE) deps options="--no-group accel"
	$(py_warn) uv run --frozen pytest $(pytest_opts)

ci: build _check _test

style: deps _style
_style:
	uv run --frozen ruff format
	uv run --frozen ruff check --fix

lint: build _lint
_lint: _style codeqc

build: deps
	uv build --clear

_build:
	uv build --clear --offline

test_poetry_add:
	TORTOISE_TEST_POETRY_ADD=1 $(py_warn) uv run --frozen pytest $(pytest_opts) tests/test_poetry_add.py
