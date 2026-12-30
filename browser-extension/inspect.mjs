// The browser serializes this function. Keep its selectors and limits inside the function.
export function readReply(doc = document) {
  const selection = doc.getSelection();
  const selected = String(selection || '').trim();
  const excluded = 'textarea,input,select,[contenteditable]:not([contenteditable="false"]),[role="textbox"]';
  if (selected) {
    if (doc.activeElement?.matches(excluded) || selection.anchorNode?.parentElement?.closest(excluded) ||
        selection.focusNode?.parentElement?.closest(excluded))
      return { issue: 'Select a reply outside the message editor.' };
    if (selected.length > 32768) return { issue: 'Select a shorter passage. The limit is 32,768 characters.' };
    return { source: 'Selection', text: selected };
  }
  const markers = '[data-message-author-role="assistant"],[data-role="assistant"],' +
    '[data-author="assistant"],[data-testid="assistant-message"],model-response,.assistant-message';
  const replies = doc.querySelectorAll(markers);
  for (let i = replies.length - 1; i >= 0; --i) {
    const item = replies[i];
    if (item.checkVisibility?.({ visibilityProperty: true, opacityProperty: true }) === false ||
        !item.getClientRects().length ||
        item.closest(excluded + ',[hidden],[aria-hidden="true"],[data-message-author-role="user"]')) continue;
    const text = item.innerText?.trim();
    if (!text) continue;
    if (text.length > 32768) return { issue: 'Reply exceeds 32,768 characters. Select a shorter passage.' };
    return { source: 'Latest recognized reply', text };
  }
  return { issue: 'No reply recognized. Select the answer on the page and reopen this tool.' };
}

export function inspect(snapshot, lint) {
  if (!snapshot?.text) return { count: null, message: snapshot?.issue || 'Page unavailable.' };
  const matches = lint(snapshot.text);
  const count = matches.length;
  const message = count === 0 ? 'No language matches' : count + (count === 1 ? ' language match' : ' language matches');
  const categories = { padding: 'filler', emotion: 'emotion', will: 'personal preference or desire',
    pressure: 'emotional pressure', self: 'persona language', classifier: 'possible persona language' };
  const names = matches.map(match => categories[match.id.split('.')[1]] || 'persona language');
  const matched = names.length ? '. Review ' + [...new Set(names)].join(', ') + '.' : '';
  const detail = snapshot.source + ' · ' + snapshot.text.length + ' characters' + matched;
  return { count, message, detail };
}
