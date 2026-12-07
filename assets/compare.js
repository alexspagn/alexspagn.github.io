for (const comparison of document.querySelectorAll("[data-compare]")) {
  const slider = comparison.querySelector(".slider");
  const updateSplit = () => {
    comparison.style.setProperty("--split", slider.value + "%");
    slider.setAttribute("aria-valuetext", slider.value + " percent observation");
  };
  slider.addEventListener("input", updateSplit);
  slider.hidden = false;
  comparison.classList.add("interactive");
  updateSplit();
}

function enableVideoComparison(slide, video) {
  const button = slide.querySelector(".clip-toggle");
  const layers = Array.from(slide.querySelectorAll(".movie-layer"), canvas => ({
    context: canvas.getContext("2d"),
    half: Number(canvas.dataset.half),
  }));
  if (!video.canPlayType("video/mp4") || layers.some(layer => !layer.context)) return;

  // Both halves are encoded side by side, so the divider always reveals the same instant.
  let animation;
  function paint() {
    if (video.paused || slide.hidden || document.hidden) return;
    if (video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
      const width = video.videoWidth / 2;
      for (const {context, half} of layers) {
        context.drawImage(video, half * width, 0, width, video.videoHeight,
                          0, 0, context.canvas.width, context.canvas.height);
      }
      slide.classList.add("movie-ready");
    }
    animation = requestAnimationFrame(paint);
  }
  video.addEventListener("playing", () => {
    cancelAnimationFrame(animation);
    button.textContent = "Pause video";
    paint();
  });
  video.addEventListener("pause", () => {
    cancelAnimationFrame(animation);
    button.textContent = "Play video";
  });
  function stillsOnly() {
    video.pause();
    slide.classList.remove("movie-ready");
    button.hidden = true;
  }
  video.addEventListener("error", stillsOnly);
  button.addEventListener("click", () => {
    if (video.paused) video.play().catch(error => {
      if (error.name !== "AbortError") stillsOnly();
    });
    else video.pause();
  });
  button.hidden = false;
}

for (const gallery of document.querySelectorAll("[data-gallery]")) {
  const slides = Array.from(gallery.querySelectorAll(".demo-slide"));
  const controls = gallery.querySelector(".gallery-controls");
  const rotation = controls.querySelector(".rotation");
  const position = controls.querySelector(".position");
  const announcement = gallery.querySelector("[aria-live]");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let index = 0;
  let rotating = !motion.matches;
  let timer;

  function schedule() {
    clearTimeout(timer);
    if (rotating && !document.hidden) {
      timer = setTimeout(() => {
        showSlide(1);
        schedule();
      }, 8000);
    }
  }
  function setRotation(enabled) {
    rotating = enabled;
    rotation.title = enabled ? "Pause slideshow" : "Play slideshow";
    rotation.setAttribute("aria-label", rotation.title);
    rotation.classList.toggle("stopped", !enabled);
    schedule();
  }
  function showSlide(direction) {
    slides[index].querySelector("video")?.pause();
    slides[index].hidden = true;
    index = (index + direction + slides.length) % slides.length;
    slides[index].hidden = false;
    position.textContent = (index + 1) + " / " + slides.length;
  }
  function navigate(direction) {
    setRotation(false);
    showSlide(direction);
    announcement.textContent = slides[index].dataset.method + ", comparison " + (index + 1) + " of " + slides.length;
  }
  controls.querySelector(".previous").addEventListener("click", () => navigate(-1));
  controls.querySelector(".next").addEventListener("click", () => navigate(1));
  rotation.addEventListener("click", () => setRotation(!rotating));
  gallery.addEventListener("focusin", event => {
    if (event.target !== rotation) setRotation(false);
  });
  gallery.addEventListener("pointerdown", event => {
    if (event.target.closest(".image-compare")) setRotation(false);
  });
  gallery.addEventListener("pointerenter", event => {
    if (event.pointerType === "mouse") clearTimeout(timer);
  });
  gallery.addEventListener("pointerleave", schedule);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) slides[index].querySelector("video")?.pause();
    schedule();
  });
  motion.addEventListener("change", () => {
    if (motion.matches) setRotation(false);
  });
  for (const slide of slides) {
    const video = slide.querySelector("video");
    if (video) enableVideoComparison(slide, video);
  }
  controls.hidden = false;
  setRotation(rotating);
}
