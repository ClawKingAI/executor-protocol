import { createUseReport } from './index.mjs';
import { report } from '../product-example.mjs';

// A direct calculation exercises the hook contract without a React dependency.
const useReport = createUseReport(calculate => calculate());
const result = useReport(report);
if (result.error) throw new Error(result.error);
console.log(result.text);
