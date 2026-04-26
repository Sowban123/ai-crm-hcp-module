import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

import { sendAIChat } from "../services/api";

export const submitChatMessage = createAsyncThunk("chat/submit", async (payload) => {
  return sendAIChat(payload);
});

const chatSlice = createSlice({
  name: "chat",
  initialState: {
    messages: [
      {
        role: "assistant",
        content:
          'Log interaction details here, for example: "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochures."'
      }
    ],
    loading: false,
    error: null
  },
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: "user", content: action.payload });
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitChatMessage.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(submitChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.messages.push({ role: "assistant", content: action.payload.message });
      })
      .addCase(submitChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
        state.messages.push({
          role: "assistant",
          content: "I couldn't process that interaction right now. Please try again."
        });
      });
  }
});

export const { addUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
