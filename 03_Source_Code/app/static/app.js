// Vue 3 (global build, bundled locally - no npm/CDN needed in the lab).
const { createApp, ref, computed, nextTick, onMounted } = Vue;

createApp({
  setup() {
    const newId = () => "web-" + Math.random().toString(36).slice(2, 8);
    const sessionId = ref(sessionStorage.getItem("sid") || newId());
    sessionStorage.setItem("sid", sessionId.value);

    const messages = ref([{ role: "bot", text: "Hi! I can file an expense claim, answer policy questions, or check a claim's status. Type \"help\" for examples." }]);
    const input = ref("");
    const busy = ref(false);
    const error = ref("");
    const scroller = ref(null);
    const state = ref({ stage: "idle", pending_slot: null, intent: null, slots: {}, trace: {} });

    const slotNames = ["category", "amount", "date", "receipt"];
    const examples = ["I spent $42 on lunch yesterday", "I want to claim a taxi", "What is the hotel limit?",
                      "status of CLM-1002", "I bought a flight for $950 on 2026-11-20, I have the receipt"];

    const quickReplies = computed(() => {
      switch (state.value.pending_slot) {
        case "receipt": return ["yes", "no receipt"];
        case "confirm": return ["yes", "no", "cancel"];
        case "category": return ["meals", "taxi", "hotel", "flight", "office supplies"];
        case "date": return ["today", "yesterday", "3 days ago"];
        default: return state.value.stage === "collecting" ? ["cancel"] : ["help"];
      }
    });

    const traceText = computed(() => {
      const ent = (state.value.trace && state.value.trace.entities) || {};
      return Object.keys(ent).length ? JSON.stringify(ent, null, 2) : "{}";
    });

    const fmt = (slot, v) => {
      if (v === null || v === undefined) return "-";
      if (slot === "amount") return "CAD " + Number(v).toFixed(2);
      if (slot === "receipt") return v ? "provided" : "not provided";
      return v;
    };

    const scrollDown = () => nextTick(() => { if (scroller.value) scroller.value.scrollTop = scroller.value.scrollHeight; });

    async function send(text) {
      text = (text || "").trim();
      if (!text || busy.value) return;
      error.value = ""; input.value = ""; busy.value = true;
      messages.value.push({ role: "user", text });
      scrollDown();
      try {
        const res = await fetch("/chat", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId.value, message: text }),
        });
        if (!res.ok) throw new Error("Server returned " + res.status);
        const data = await res.json();
        messages.value.push({ role: "bot", text: data.text });
        state.value = { stage: data.stage, pending_slot: data.pending_slot, intent: data.intent,
                        slots: data.slots || {}, trace: data.trace || {} };
      } catch (e) {
        error.value = "Could not reach the assistant: " + e.message;
      } finally {
        busy.value = false; scrollDown();
      }
    }

    async function newSession() {
      try { await fetch("/reset/" + sessionId.value, { method: "POST" }); } catch (_) {}
      sessionId.value = newId(); sessionStorage.setItem("sid", sessionId.value);
      messages.value = [{ role: "bot", text: "New session started. How can I help?" }];
      state.value = { stage: "idle", pending_slot: null, intent: null, slots: {}, trace: {} };
      error.value = "";
    }

    onMounted(scrollDown);
    return { sessionId, messages, input, busy, error, scroller, state, slotNames, examples,
             quickReplies, traceText, fmt, send, newSession };
  },
}).mount("#app");
