# React report hook

A hook is a function React calls during rendering. Create this one once, outside the component. Passing React's [useMemo](https://react.dev/reference/react/useMemo) lets the host reuse a calculation when the input stays the same.

```jsx
import {useMemo} from 'react';
import {createUseReport} from './adapters/react/index.mjs';

const useReport = createUseReport(useMemo);

export function Report({reply}) {
  const {text, error} = useReport(reply);
  return error ? <p role="alert">{error}</p> : <pre>{text}</pre>;
}
```

Mount the component only after the last chunk arrives. The hook exposes a null text value on failure. Render it as an ordinary string and keep the original reply out of error logs. See [product checks](product-checks.md).

Run `node adapters/react/example.mjs` and `node --test tests/products.test.mjs`. The dependency-free example calls the calculation directly. For a host-rendered check, run `node adapters/react/render.mjs` in a checkout with React and React DOM installed.
