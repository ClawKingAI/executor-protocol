# Chrome extension

Run from the repository root with Node.js 20.6 or newer. Use a new directory for each build.

```sh
node adapters/chrome/example.mjs ./xp-chrome
node --test --test-name-pattern='chrome package' tests/extensions.test.mjs
```

In an authorized test profile follow Chrome’s [Load unpacked procedure](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world). Choose the generated `xp-chrome` folder. Open a web chat, select one answer, and activate Executor Protocol from the toolbar. Check that the popup says Selection. Clear the selection on a supported chat layout and reopen the popup to check a response as it appears. Pause checks, wait for an edit, then resume and compare the counts.

Chrome grants [temporary tab access](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab) after user activation. The extension reads the main document only and never transmits chat content. A browser-protected page can deny access. See [supported layouts and limits](../browser-extension/README.md). Remove the unpacked extension from the profile after testing.
