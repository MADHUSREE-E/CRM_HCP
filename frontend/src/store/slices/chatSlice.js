import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { sendChatMessage } from '../../services/api';
import { updateFormFields, replaceFormFields } from './interactionSlice';

export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, interactionId, currentFormState, preferredLanguage = 'en' }, { dispatch, rejectWithValue }) => {
    try {
      const response = await sendChatMessage({
        message,
        interaction_id: interactionId || null,
        current_form_state: currentFormState || {},
        preferred_language: preferredLanguage,
      });

      const { extracted_fields, tool_used, language_info } = response.data;
      if (extracted_fields && Object.keys(extracted_fields).length > 0) {
        // A fresh interaction description (extract_and_log_interaction)
        // REPLACES the form so stale values from the previous paragraph
        // don't leak through. An edit_interaction call only updates the
        // specific fields the user mentioned (merge).
        if (tool_used === 'extract_and_log_interaction') {
          dispatch(replaceFormFields(extracted_fields));
        } else {
          dispatch(updateFormFields(extracted_fields));
        }
      }

      return { ...response.data, language_info };
    } catch (error) {
      return rejectWithValue(error.message || 'Failed to get AI response');
    }
  }
);

const GREETING = {
  id: 'greeting-0',
  role: 'assistant',
  content:
    "Hi! I'm your AI assistant. Describe your interaction with an HCP and I'll fill in all the details for you automatically. You can use English, Telugu, or Hindi!\n\nFor example: *\"Met Dr. Patel at City Hospital today at 2pm, discussed Cardivex efficacy data with her team, shared 3 product brochures and 10 samples, she was very interested and asked for a follow-up.\"*",
  timestamp: new Date().toISOString(),
  tool_used: null,
  language_info: null,
};

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [GREETING],
    isLoading: false,
    error: null,
    detectedLanguage: 'en',
  },
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({
        id: `user-${Date.now()}`,
        role: 'user',
        content: action.payload,
        timestamp: new Date().toISOString(),
        tool_used: null,
        language_info: null,
      });
    },
    clearError(state) {
      state.error = null;
    },
    resetChat(state) {
      state.messages = [GREETING];
      state.isLoading = false;
      state.error = null;
      state.detectedLanguage = 'en';
    },
    setDetectedLanguage(state, action) {
      state.detectedLanguage = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.isLoading = false;
        const { language_info } = action.payload;
        if (language_info) {
          state.detectedLanguage = language_info.detected_language;
        }
        state.messages.push({
          id: `ai-${Date.now()}`,
          role: 'assistant',
          content: action.payload.reply,
          timestamp: new Date().toISOString(),
          tool_used: action.payload.tool_used,
          language_info: language_info,
        });
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload || 'Unknown error';
        state.messages.push({
          id: `error-${Date.now()}`,
          role: 'assistant',
          content: `⚠️ Error: ${action.payload || 'Failed to reach AI assistant. Please check your connection and try again.'}`,
          timestamp: new Date().toISOString(),
          tool_used: null,
          isError: true,
          language_info: null,
        });
      });
  },
});

export const { addUserMessage, clearError, resetChat, setDetectedLanguage } = chatSlice.actions;
export default chatSlice.reducer;
