import { configureStore } from "@reduxjs/toolkit";

import chatReducer from "./store/chatSlice";
import interactionReducer from "./store/interactionSlice";

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
    chat: chatReducer
  }
});
