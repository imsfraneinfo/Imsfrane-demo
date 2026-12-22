(() => {
  const gallery = document.querySelector(".canyoning-slider");
  if (!gallery) return;

  const track = gallery.querySelector(".canyoning-slider-track");
  const controls = gallery.querySelector(".canyoning-slider-controls");
  const [previous, next] = controls.querySelectorAll("button");
  const counter = controls.querySelector("[aria-live]");
  const count = track.children.length;
  const direction = getComputedStyle(track).direction === "rtl" ? -1 : 1;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");

  const current = () => Math.min(count - 1, Math.round(Math.abs(track.scrollLeft) / track.clientWidth));

  function update() {
    const index = current();
    previous.disabled = index === 0;
    next.disabled = index === count - 1;
    const position = `${index + 1} / ${count}`;
    if (counter.textContent !== position) counter.textContent = position;
  }

  controls.addEventListener("click", event => {
    const button = event.target.closest("button[data-step]");
    if (!button) return;

    const index = current() + Number(button.dataset.step);
    track.scrollTo({left: direction * track.clientWidth * index, behavior: motion.matches ? "auto" : "smooth"});
  });
  track.addEventListener("scroll", update, {passive: true});
  update();
  controls.hidden = false;
})();
