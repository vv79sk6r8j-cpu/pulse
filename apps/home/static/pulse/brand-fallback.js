document.querySelectorAll("img[data-brand-fallback]").forEach(img => {
  const fallback = () => {
    if (img.getAttribute("src") !== img.dataset.brandFallback) img.src = img.dataset.brandFallback;
  };
  img.addEventListener("error", fallback);
  if (img.complete && !img.naturalWidth) fallback();
});
