function favoriteShortcut(event, chat) {
  if (!event.metaKey || event.altKey || event.ctrlKey || event.shiftKey ||
      event.defaultPrevented || event.isComposing || event.keyCode === 229 ||
      event.target?.closest?.('[data-keybinding-capture]')) return false;
  const digit = /^[1-9]$/.test(event.key) ? event.key : /^Digit([1-9])$/.exec(event.code)?.[1];
  if (!digit) return false;
  const context = chat.getShortcutContext(event.target);
  const doc = event.target?.ownerDocument ?? document;
  if (context.modelPickerOpen || context.terminalFocus || context.previewFocus ||
      (context.editableFocus && !event.target?.closest?.('[data-testid="composer-editor"]')) ||
      doc.querySelector('[role="alertdialog"],[role="dialog"][aria-modal="true"],[data-mcp-app-fullscreen],[data-slot="menu-popup"][data-open]')) return false;
  const composer = chat.composerRef.current;
  if (!composer) return false;
  event.preventDefault();
  event.stopImmediatePropagation();
  if (!event.repeat) composer.chooseFavorite(Number(digit)-1);
  return true;
}
