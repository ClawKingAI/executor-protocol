# Firefox extension

Build the unpacked extension with Node.js 20.6 or newer from the repository root.

```sh
node adapters/firefox/example.mjs ./xp-firefox
node --test --test-name-pattern='firefox package' tests/extensions.test.mjs
```

For a [temporary installation](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/), open the authorized Firefox test profile’s debugging page, choose This Firefox, select Load Temporary Add-on, then choose `xp-firefox/manifest.json`. Select an answer in a chat and open the extension. Try Pause checks and Resume checks. Close the popup to stop. Reload after rebuilding or remove the temporary add-on when finished.

Firefox receives its own manifest with an extension identifier and [no data collection declared](https://extensionworkshop.com/documentation/develop/firefox-builtin-data-consent/). The [page reader](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/scripting/executeScript) needs a toolbar action and runs in the active tab. A temporary installation does not establish store approval or signature status. See [selection, automatic detection and limits](../browser-extension/README.md).
