import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import { createInteraction, fetchInteractions, updateInteraction } from "../services/api";

// ================= INITIAL STATE =================

const emptyForm = {
  id: null,
  hcp_name: "",
  interaction_type: "Meeting",
  interaction_date: new Date().toISOString().slice(0, 10),
  interaction_time: new Date().toTimeString().slice(0, 5),
  attendees: "",
  topics_discussed: "",
  materials_shared: "",
  samples_distributed: "",
  sentiment: "Neutral",
  outcomes: "",
  follow_up_actions: "",
  summary: ""
};

// ================= THUNKS =================

export const loadInteractions = createAsyncThunk("interaction/load", async () => {
  return fetchInteractions();
});

export const saveInteraction = createAsyncThunk("interaction/save", async (formData) => {
  const interaction_datetime = new Date(
    `${formData.interaction_date}T${formData.interaction_time}`
  ).toISOString();

  const payload = {
    ...formData,
    interaction_datetime
  };

  delete payload.interaction_date;
  delete payload.interaction_time;

  if (formData.id) {
    const { id, ...updatePayload } = payload;
    return updateInteraction(id, updatePayload);
  }

  return createInteraction({ ...payload, source: "manual" });
});

// ================= HELPER =================

function applyInteractionToForm(target, data) {
  const datetime = data.interaction_datetime
    ? new Date(data.interaction_datetime)
    : new Date();

  target.id = data.interaction_id || data.id || null;
  target.hcp_name = data.hcp_name || "";
  target.interaction_type = data.interaction_type || "Meeting";
  target.interaction_date = datetime.toISOString().slice(0, 10);
  target.interaction_time = datetime.toTimeString().slice(0, 5);
  target.attendees = data.attendees || "";
  target.topics_discussed = data.topics_discussed || "";
  target.materials_shared = data.materials_shared || "";
  target.samples_distributed = data.samples_distributed || "";
  target.sentiment = data.sentiment || "Neutral";
  target.outcomes = data.outcomes || "";
  target.follow_up_actions = data.follow_up_actions || "";
  target.summary = data.summary || "";
}

// ================= SLICE =================

const interactionSlice = createSlice({
  name: "interaction",
  initialState: {
    form: emptyForm,
    items: [],
    loading: false,
    error: null
  },

  reducers: {
    setField(state, action) {
      const { field, value } = action.payload;
      state.form[field] = value;
    },

    hydrateFormFromAI(state, action) {
      const ai = action.payload || {};

      if (ai.hcp_name) state.form.hcp_name = ai.hcp_name;

      if (ai.summary) {
        state.form.summary = ai.summary;
        state.form.topics_discussed = ai.summary;
        state.form.outcomes = ai.summary;
      }

      if (ai.sentiment) state.form.sentiment = ai.sentiment;

      if (ai.follow_up && ai.follow_up.trim() !== "") {
        state.form.follow_up_actions = ai.follow_up;
      } else if (ai.summary && ai.summary.toLowerCase().includes("follow")) {
        state.form.follow_up_actions = "Follow up required";
      }
    },

    startNewInteraction(state) {
      state.form = {
        ...emptyForm,
        interaction_date: new Date().toISOString().slice(0, 10),
        interaction_time: new Date().toTimeString().slice(0, 5)
      };
    },

    editExistingInteraction(state, action) {
      state.form = { ...emptyForm };
      applyInteractionToForm(state.form, action.payload);
    }
  },

  extraReducers: (builder) => {
    builder
      .addCase(loadInteractions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(loadInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(loadInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })

      .addCase(saveInteraction.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(saveInteraction.fulfilled, (state, action) => {
        state.loading = false;

        const saved = action.payload;
        const index = state.items.findIndex((item) => item.id === saved.id);

        if (index >= 0) {
          state.items[index] = saved;
        } else {
          state.items.unshift(saved);
        }

        state.form = { ...emptyForm };
        applyInteractionToForm(state.form, saved);
      })
      .addCase(saveInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      });
  }
});

// ================= EXPORT =================

export const {
  setField,
  hydrateFormFromAI,
  startNewInteraction,
  editExistingInteraction
} = interactionSlice.actions;

export default interactionSlice.reducer;