# Ollama Modelfile

[Native file](../adapters/ollama/Modelfile) · [Python example](../adapters/ollama/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/ollama/example.py
```

The `FROM` line selects the base model. The `SYSTEM` block adds the core instructions. First check `ollama list` and change the base to an installed model with a system-aware template. Use a fresh local name so an existing customization survives.

```sh
ollama create executor-protocol-local -f adapters/ollama/Modelfile
ollama show --modelfile executor-protocol-local
ollama run executor-protocol-local "Count the rows in the missing file rows.csv."
```

The create command writes a local model definition and can fetch missing model data. Review the stored instruction and check that the result reports the missing file. Avoid injecting the rule again at request time.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/ollama/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_ollama`](../tests/test_surfaces_ab.py)

[Product documentation](https://docs.ollama.com/modelfile)
