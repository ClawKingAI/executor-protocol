# Safari web extension

Run from the repository root with Node.js 20.6 or newer. The first command builds the web resources. The test runs the bundled language checker on changing replies and checks the requested permissions.

```sh
node adapters/safari/example.mjs ./xp-safari
node --test --test-name-pattern='safari package' tests/extensions.test.mjs
```

Safari distributes web extensions through a containing app. On a Mac with full Xcode, Apple’s [Safari web extension packager](https://developer.apple.com/documentation/safariservices/packaging-a-web-extension-for-safari) creates the project.

```sh
xcrun safari-web-extension-packager "$PWD/xp-safari" --copy-resources
```

Review manifest compatibility warnings and the target platforms before building. Use an authorized signing identity. Run the containing app, enable the extension for the chosen test page and open its toolbar action on a selected reply. Check a second reply while the popup is open. Confirm unavailable text produces a distinct status. The extension asks for temporary tab access and script execution. Safari’s site permissions still apply.

A Node test cannot prove native packaging, signing, device behavior or App Store acceptance. See [privacy and selection limits](../browser-extension/README.md).
