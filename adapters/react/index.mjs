import { review } from '../product.mjs';

export function createUseReport(useMemo) {
  if (typeof useMemo !== 'function') throw new TypeError('Supply React.useMemo');
  return function useReport(text) {
    return useMemo(() => {
      try {
        return {text: review(text), error: null};
      } catch (error) {
        return {text: null, error: error.message};
      }
    }, [text]);
  };
}
