document.addEventListener("DOMContentLoaded", () => {
  const status = document.getElementById("kes-status");
  document.querySelectorAll("[data-kes-copy]").forEach(button => {
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(button.dataset.kesCopy);
        status.textContent = "Скопировано: " + button.dataset.kesCopy;
      } catch {
        status.textContent = "Не удалось скопировать код. Выделите его вручную.";
      }
    });
  });
});
