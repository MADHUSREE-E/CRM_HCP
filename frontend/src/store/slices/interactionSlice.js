import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import {
  saveInteraction,
  updateInteraction,
  fetchInteraction,
  fetchInteractions,
  deleteInteraction,
} from '../../services/api';

const INITIAL_FORM = {
  hcp_id: null,
  hcp_name: '',
  hcp_specialty: '',
  interaction_type: '',
  interaction_date: '',
  interaction_time: '',
  location: '',
  attendees: [],
  products_discussed: [],
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  objectives: '',
  notes: '',
  ai_summary: '',
  sentiment: '',
  follow_up_actions: [],
  next_steps: '',
};

export const saveInteractionThunk = createAsyncThunk(
  'interaction/save',
  async (_, { getState }) => {
    const { formData, savedInteractionId } = getState().interaction;

    const payload = {
      hcp_id: formData.hcp_id || null,
      hcp_name: formData.hcp_name || null,
      rep_name: formData.rep_name || null,
      interaction_type: formData.interaction_type || null,
      location: formData.location || null,
      attendees: formData.attendees || [],
      products_discussed: formData.products_discussed || [],
      topics_discussed: formData.topics_discussed || null,
      materials_shared: formData.materials_shared || [],
      samples_distributed: formData.samples_distributed || [],
      objectives: formData.objectives || null,
      notes: formData.notes || null,
      ai_summary: formData.ai_summary || null,
      sentiment: formData.sentiment || null,
      follow_up_actions: formData.follow_up_actions || [],
      next_steps: formData.next_steps || null,
      interaction_date: buildISODate(formData.interaction_date, formData.interaction_time),
    };

    if (savedInteractionId) {
      const response = await updateInteraction(savedInteractionId, payload);
      return response.data;
    }
    const response = await saveInteraction(payload);
    return response.data;
  }
);

function buildISODate(date, time) {
  if (!date) return null;
  if (time) {
    return `${date}T${time}:00`;
  }
  return `${date}T00:00:00`;
}

// Splits an ISO datetime string back into separate date + time fields
// for the form. e.g. "2026-05-05T15:00:00" -> { date: "2026-05-05", time: "15:00" }
function splitISODate(iso) {
  if (!iso) return { date: '', time: '' };
  const s = String(iso);
  const [datePart, timePart] = s.split('T');
  return {
    date: datePart || '',
    time: timePart ? timePart.slice(0, 5) : '',
  };
}

// Fetches a saved interaction from the database and returns it.
// The form-loading happens in the loadFormData reducer.
export const loadInteractionThunk = createAsyncThunk(
  'interaction/load',
  async (id) => {
    const response = await fetchInteraction(id);
    return response.data;
  }
);

// Fetches the list of all saved interactions for the dropdown.
export const fetchInteractionsListThunk = createAsyncThunk(
  'interaction/fetchList',
  async () => {
    const response = await fetchInteractions();
    return response.data;
  }
);

// Deletes a saved interaction by id, then refreshes the list.
// If the deleted record was the one currently loaded in the form, the
// reducer also clears the form (so the user isn't left looking at a ghost).
export const deleteInteractionThunk = createAsyncThunk(
  'interaction/delete',
  async (id, { dispatch }) => {
    await deleteInteraction(id);
    dispatch(fetchInteractionsListThunk());
    return id;
  }
);

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    formData: { ...INITIAL_FORM },
    highlightedFields: [],
    savedInteractionId: null,
    saveStatus: 'idle',
    savedList: [],          // all saved interactions for the dropdown
    listStatus: 'idle',     // idle | loading | loaded | error
    isDirty: false,         // true when formData has changes not yet saved
  },
  reducers: {
    // Merge — used for edit_interaction (only update fields the user mentioned).
    // Empty/null values are skipped so existing data is preserved.
    updateFormFields(state, action) {
      const fields = action.payload || {};
      const updated = [];

      Object.entries(fields).forEach(([key, value]) => {
        if (!(key in INITIAL_FORM)) return;
        const isEmpty =
          value === null ||
          value === undefined ||
          value === '' ||
          (Array.isArray(value) && value.length === 0);
        if (!isEmpty) {
          state.formData[key] = value;
          updated.push(key);
        }
      });

      state.highlightedFields = updated;
      // An edit means the form has changes that aren't in the saved record
      if (updated.length > 0) {
        state.isDirty = true;
        if (state.saveStatus === 'saved') state.saveStatus = 'idle';
      }
    },

    // Replace — used for extract_and_log_interaction (a fresh paragraph).
    // Resets ALL form fields first, then applies the new extraction. This
    // prevents stale data from a previous interaction leaking into a new one.
    replaceFormFields(state, action) {
      const fields = action.payload || {};
      const updated = [];

      // Wipe the form back to a blank slate
      state.formData = { ...INITIAL_FORM, attendees: [], products_discussed: [], materials_shared: [], samples_distributed: [], follow_up_actions: [] };
      state.savedInteractionId = null; // a new paragraph = a new record
      state.saveStatus = 'idle';        // clear the stale "✓ Saved!" indicator
      state.isDirty = true;             // there's now unsaved data on the form

      Object.entries(fields).forEach(([key, value]) => {
        if (!(key in INITIAL_FORM)) return;
        const isEmpty =
          value === null ||
          value === undefined ||
          value === '' ||
          (Array.isArray(value) && value.length === 0);
        if (!isEmpty) {
          state.formData[key] = value;
          updated.push(key);
        }
      });

      state.highlightedFields = updated;
    },

    clearHighlights(state) {
      state.highlightedFields = [];
    },

    resetForm(state) {
      state.formData = { ...INITIAL_FORM };
      state.highlightedFields = [];
      state.savedInteractionId = null;
      state.saveStatus = 'idle';
      state.isDirty = false;
    },

    resetSaveStatus(state) {
      state.saveStatus = 'idle';
    },
  },

  extraReducers: (builder) => {
    builder
      // ── Save (POST/PUT) ──────────────────────────────────────────
      .addCase(saveInteractionThunk.pending, (state) => {
        state.saveStatus = 'saving';
      })
      .addCase(saveInteractionThunk.fulfilled, (state, action) => {
        state.saveStatus = 'saved';
        state.savedInteractionId = action.payload.id;
        state.isDirty = false;
      })
      .addCase(saveInteractionThunk.rejected, (state) => {
        state.saveStatus = 'error';
      })

      // ── Load list of saved interactions ──────────────────────────
      .addCase(fetchInteractionsListThunk.pending, (state) => {
        state.listStatus = 'loading';
      })
      .addCase(fetchInteractionsListThunk.fulfilled, (state, action) => {
        state.listStatus = 'loaded';
        state.savedList = action.payload || [];
      })
      .addCase(fetchInteractionsListThunk.rejected, (state) => {
        state.listStatus = 'error';
      })

      // ── Delete a saved interaction ───────────────────────────────
      .addCase(deleteInteractionThunk.fulfilled, (state, action) => {
        const deletedId = action.payload;
        // Optimistically remove from the in-memory list (the refetch will
        // also fix it, but this avoids a brief flicker)
        state.savedList = state.savedList.filter((it) => it.id !== deletedId);

        // If we were viewing the one that just got deleted, clear the form
        if (state.savedInteractionId === deletedId) {
          state.formData = { ...INITIAL_FORM };
          state.savedInteractionId = null;
          state.highlightedFields = [];
          state.saveStatus = 'idle';
        }
      })

      // ── Load a single saved interaction into the form ────────────
      .addCase(loadInteractionThunk.fulfilled, (state, action) => {
        const data = action.payload || {};
        const { date, time } = splitISODate(data.interaction_date);

        state.formData = {
          hcp_id: data.hcp_id ?? data.hcp?.id ?? null,
          // Prefer the snapshot stored on the interaction itself; fall back to
          // the joined HCP record only if no snapshot was saved (legacy rows).
          hcp_name: data.hcp_name || data.hcp?.name || '',
          hcp_specialty: data.hcp?.specialty || '',
          interaction_type: data.interaction_type || '',
          interaction_date: date,
          interaction_time: time,
          location: data.location || '',
          attendees: data.attendees || [],
          products_discussed: data.products_discussed || [],
          topics_discussed: data.topics_discussed || '',
          materials_shared: data.materials_shared || [],
          samples_distributed: data.samples_distributed || [],
          objectives: data.objectives || '',
          notes: data.notes || '',
          ai_summary: data.ai_summary || '',
          sentiment: data.sentiment || '',
          follow_up_actions: data.follow_up_actions || [],
          next_steps: data.next_steps || '',
        };
        state.savedInteractionId = data.id;
        state.highlightedFields = Object.keys(state.formData).filter(
          (k) => {
            const v = state.formData[k];
            if (Array.isArray(v)) return v.length > 0;
            return v !== '' && v !== null && v !== undefined;
          }
        );
        state.saveStatus = 'saved';
        state.isDirty = false;  // freshly loaded record has no unsaved changes
      });
  },
});

export const {
  updateFormFields,
  replaceFormFields,
  clearHighlights,
  resetForm,
  resetSaveStatus,
} = interactionSlice.actions;

export default interactionSlice.reducer;
