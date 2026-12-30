# Check a web chat reply

Build a complete unpacked extension from the repository root using one target below. These commands create fresh directories, leave existing directories untouched and make no network requests. The source folder alone lacks the packaged checker.

```sh
node adapters/chrome/example.mjs ./xp-chrome
node adapters/firefox/example.mjs ./xp-firefox
node adapters/safari/example.mjs ./xp-safari
node --test tests/extensions.test.mjs
```

Use the target guide for [Chrome](../docs/chrome.md), [Firefox](../docs/firefox.md) or [Safari](../docs/safari.md). Invoking a build command without a destination checks a temporary package and removes it.

## Choose what to check

1. Select the reply on a normal web page and open the extension from the toolbar. The popup checks the selection. Without a selection, it looks for the latest rendered reply with an assistant marker.
2. Read the matching rule count and categories. Repeated phrases can trigger the same rule once. Check quotations and context before editing. Zero matches do not establish accuracy.
3. Keep the popup open to check changing output approximately once per second. Use Pause checks to freeze the current result or close the popup to stop. No service remains active between openings.

The extension never edits the chat or stores or uploads the text. It requests only `activeTab` and `scripting`, which allow a local page reader to run after a toolbar action. No analytics, network service, automatic cross-site background access or model call is included.

## Coverage and limits

The page reader recognizes visible replies marked with `data-message-author-role="assistant"`, `data-role="assistant"`, `data-author="assistant"`, `data-testid="assistant-message"`, `model-response` or `.assistant-message`. Select the text manually on other layouts. Page markup can misidentify the author. The extension checks one reply or selection at a time, up to 32,768 UTF-16 code units, the units used by JavaScript strings. Some symbols count as two units.

Browser-internal pages, protected pages, embedded frames, private components and text drawn as images can prevent access. The popup reports unavailable content separately from a reply with zero matches. It cannot intercept what the model generates or guarantee that text was checked before display.
