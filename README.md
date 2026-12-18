# HeraldPica Corpus

Clean source text while keeping the original offsets and bibliographic identifiers needed for alignment.

Keep editions of the same work identifiable when creating windows for training and evaluation.

## Local checks

Use Python 3.11 in a virtual environment.

```sh
python -m pip install -e . pytest
python -m pytest -q tests
```

These checks exercise software behavior. They do not establish production performance.

## License

[Apache License 2.0](LICENSE) applies to the code. External resources are subject to their own terms.

[Explore HeraldPica](https://github.com/HeraldPica/heraldpica)
