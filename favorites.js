// Use the same environment, eligible models, and ordering as the Favorites tab.
const favoriteActions = new WeakMap();
function useFavoriteKeys(props, trigger, open) {
  const {favorites} = m(props.environmentId);
  Z.useLayoutEffect(() => {
    const button = trigger.current;
    if (!button || !props.isComposerOwned || open || props.disabled) return;
    favoriteActions.set(button, index => {
      const keys = new Set(favorites.map(sn));
      const entries = props.instanceEntries;
      const rows = [];
      for (const entry of entries) {
        const {instanceId, driverKind, continuationGroupKey} = entry;
        if (props.lockedProvider != null && (driverKind !== props.lockedProvider ||
            (props.lockedContinuationGroupKey && continuationGroupKey !== props.lockedContinuationGroupKey))) continue;
        for (const option of props.modelOptionsByInstance.get(instanceId) ?? []) {
          const key = le(instanceId, option.slug);
          if (!keys.has(key) || !Gt({entry, option, activeInstanceId:props.activeInstanceId, activeModel:props.model})) continue;
          keys.delete(key);
          if (!props.getModelDisabledReason?.(instanceId, option.slug))
            rows.push({...option, instanceId, driverKind});
        }
      }
      const row = i(rows, {groupFavorites:false, instanceOrder:entries.map(un)})[index];
      if (!row || row.isUnavailable) return;
      const model = w(row.driverKind, row.slug, props.modelOptionsByInstance.get(row.instanceId));
      if (model) props.onInstanceModelChange(row.instanceId, model, {focusComposer:false});
    });
    return () => favoriteActions.delete(button);
  });
}
export function chooseFavorite(form, index) {
  const root = form?.closest('[data-slot="composer-shell"]') ?? form;
  for (const button of root?.querySelectorAll('button[data-chat-provider-model-picker]:not(:disabled)') ?? []) {
    const action = favoriteActions.get(button);
    if (action && !button.closest('[inert]')) return action(index);
  }
}
