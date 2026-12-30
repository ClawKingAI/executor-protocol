# Publish a reviewed version

The public source, npm packages, Python Package Index (PyPI) and Model Context Protocol (MCP) Registry have separate publication records. A package build or a dry run changes no registry. Use an authorized maintainer account for each destination and confirm name ownership first. Run the commands from a clean checkout on the main branch.

## Verify and build

Use the [test environment](../CONTRIBUTING.md) with the optional counting dependencies and the native compilers. Create a fresh distribution directory for this version. An existing directory stops the build to prevent mixing releases.

```sh
set -eu
test -z "$(git status --porcelain)"
test "$(git branch --show-current)" = main
sh scripts/test.sh all
sh scripts/coverage.sh
measured=$(mktemp)
./xp count > "$measured"
diff -u docs/token-counts.md "$measured"
python3 -m pip install build twine
mkdir -p dist
mkdir dist/0.1.0
python3 -m build packages/pypi --outdir dist/0.1.0
python3 -m twine check --strict dist/0.1.0/*.whl dist/0.1.0/*.tar.gz
(cd packages/npm && npm pack --pack-destination ../../dist/0.1.0)
(cd mcp-server && npm pack --pack-destination ../dist/0.1.0)
npm publish --dry-run --access public dist/0.1.0/executor-protocol-0.1.0.tgz
npm publish --dry-run --access public dist/0.1.0/executor-protocol-mcp-0.1.0.tgz
```

Read each package file list, the staged changes and the test results. Verify the test installation of both npm archives together, since the server depends on the library. Confirm that the registry record, package versions and MCP namespace agree. Use a new version for a new release.

## Publish the source

If this checkout has no origin, run `git remote add origin https://github.com/ClawKingAI/executor-protocol.git` once. Confirm that the remote points to this repository. Stop on disagreement. Push the reviewed commit without rewriting history.

```sh
git remote get-url origin
git push -u origin main
git rev-parse HEAD
git ls-remote origin refs/heads/main
```

Check both commit identifiers and all three hosted workflows before publishing packages.

## Publish the JavaScript packages

Use [npm publish](https://docs.npmjs.com/cli/v11/commands/npm-publish/) with the reviewed archives. Publish the dependency first and confirm its version resolves before publishing the server.

```sh
npm whoami
npm publish --access public dist/0.1.0/executor-protocol-0.1.0.tgz
npm view executor-protocol@0.1.0 version
npm publish --access public dist/0.1.0/executor-protocol-mcp-0.1.0.tgz
npm view executor-protocol-mcp@0.1.0 version mcpName
```

## Publish the Python package

Use an authorized publishing identity as described in the [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/). Never put a credential into source or shell history.

```sh
python3 -m twine upload dist/0.1.0/executor_protocol-0.1.0-py3-none-any.whl dist/0.1.0/executor_protocol-0.1.0.tar.gz
python3 -m pip index versions executor-protocol
```

## List the server

The [MCP Registry quickstart](https://modelcontextprotocol.io/registry/quickstart) describes the publisher tool and supported identity checks. Verify the exact [server record](../mcp-server/server.json) and the npm package's `mcpName`. Authentication must control the declared namespace. A separate authorization may be needed for first-time registry login.

```sh
(cd mcp-server && mcp-publisher login github && mcp-publisher publish)
curl -fsS 'https://registry.modelcontextprotocol.io/v0.1/servers/io.github.clawkingai%2Fexecutor-protocol-mcp/versions/0.1.0'
```

Confirm a clean install from each registry and repeat the [client check](mcp.md). Record the returned version and the actual tool, resource and prompt results. A listing alone cannot establish that a client launched the server.
