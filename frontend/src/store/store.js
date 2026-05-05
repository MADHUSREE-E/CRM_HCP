import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from './slices/interactionSlice';
import chatReducer from './slices/chatSlice';

const STORAGE_KEY = 'hcp_crm_state_v1';

// Read persisted state from localStorage on app boot. We only persist the
// interaction draft (formData + savedInteractionId). Chat history resets on
// refresh, which is fine — the user can always see their saved record.
function loadPersistedState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return undefined;
    const parsed = JSON.parse(raw);
    if (!parsed?.interaction?.formData) return undefined;

    return {
      interaction: {
        formData: parsed.interaction.formData,
        savedInteractionId: parsed.interaction.savedInteractionId ?? null,
        highlightedFields: [],
        saveStatus: parsed.interaction.savedInteractionId ? 'saved' : 'idle',
        savedList: [],
        listStatus: 'idle',
        isDirty: parsed.interaction.isDirty ?? false,
      },
    };
  } catch (err) {
    console.warn('Could not restore persisted state:', err);
    return undefined;
  }
}

function persistState(state) {
  try {
    const toSave = {
      interaction: {
        formData: state.interaction.formData,
        savedInteractionId: state.interaction.savedInteractionId,
        isDirty: state.interaction.isDirty,
      },
    };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(toSave));
  } catch (err) {
    // localStorage may be full or unavailable (private mode) — fail silently
  }
}

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
    chat: chatReducer,
  },
  preloadedState: loadPersistedState(),
});

// Debounced subscription so we don't write to localStorage on every keystroke
let saveTimer = null;
store.subscribe(() => {
  if (saveTimer) clearTimeout(saveTimer);
  saveTimer = setTimeout(() => persistState(store.getState()), 250);
});
