(function () {
  const root = document.querySelector("[data-live-session]");
  if (!root) return;

  if (root.dataset.myServing === "1" && !document.title.startsWith("(YOUR TURN!)")) {
    document.title = "(YOUR TURN!) " + document.title;
  }

  const sessionId = root.dataset.liveSession;

  async function refresh() {
    if (document.hidden) return;

    try {
      const response = await fetch(`/api/session/${sessionId}`, { cache: "no-store" });
      if (!response.ok) return;

      const data = await response.json();
      const signature =
        (data.open ? "1" : "0") +
        "|" +
        data.waiting.map((entry) => entry.id).join(",") +
        "|" +
        (data.serving ? data.serving.id : "");

      if (signature !== root.dataset.signature) {
        window.location.reload();
        return;
      }

      const stamp = document.querySelector("#updated-at");
      if (stamp) stamp.textContent = "Updated " + data.updated_at;
    } catch (error) {
      // Keep the last good view; the next poll will try again.
    }
  }

  window.setInterval(refresh, 8000);
})();
