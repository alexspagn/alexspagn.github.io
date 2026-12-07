for (const comparison of document.querySelectorAll("[data-compare]")) {
  const slider = comparison.querySelector("input[type=range]");
  const updateSplit = () => {
    comparison.style.setProperty("--split", slider.value + "%");
    slider.setAttribute("aria-valuetext", slider.value + " percent observation");
  };
  slider.addEventListener("input", updateSplit);
  slider.hidden = false;
  comparison.classList.add("interactive");
  updateSplit();
}
