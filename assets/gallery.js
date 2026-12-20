const viewer = document.querySelector(".viewer");
const frame = viewer.querySelector(".viewer__frame");
const image = viewer.querySelector(".viewer__image");
const zoom = viewer.querySelector('[data-action="zoom"]');
let slides = [];
let current = 0;
let outgoing;

function clearTransition() {
  outgoing?.remove();
  outgoing = null;
}

function setZoom(active) {
  if (active) clearTransition();
  frame.classList.toggle("viewer__frame--zoom", active);
  zoom.setAttribute("aria-pressed", active);
  frame.scrollTo(0, 0);
}

function showSlide(index) {
  clearTransition();
  if (viewer.open && image.naturalWidth && image.animate &&
      !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const previous = image.cloneNode();
    previous.classList.add("viewer__image--outgoing");
    previous.setAttribute("aria-hidden", "true");
    frame.append(previous);
    outgoing = previous;
  }
  current = (index + slides.length) % slides.length;
  const slide = slides[current];
  image.src = slide.href;
  image.alt = slide.querySelector("img").alt;
  viewer.querySelector(".viewer__caption").textContent =
    `${current + 1} / ${slides.length} · ${image.alt}`;
  setZoom(false);
  if (outgoing) fadePrevious(outgoing);
}

async function fadePrevious(previous) {
  try {
    await image.decode();
    if (outgoing !== previous) return;
    await previous.animate([{ opacity: 1 }, { opacity: 0 }], {
      duration: 280,
      easing: "ease-in-out",
      fill: "forwards",
    }).finished;
  } catch {
    // A navegação rápida pode interromper a decodificação ou a animação.
  } finally {
    if (outgoing === previous) clearTransition();
  }
}

if (typeof viewer.showModal === "function") {
  for (const gallery of document.querySelectorAll(".gallery")) {
    const links = [...gallery.querySelectorAll(".gallery__tile")];
    links.forEach((link, index) => {
      link.addEventListener("click", (event) => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        slides = links;
        viewer.querySelector("#screen-heading").textContent = gallery.dataset.name;
        showSlide(index);
        viewer.showModal();
      });
    });
  }
}

async function closeViewer() {
  if (!viewer.open || viewer.classList.contains("viewer--closing")) return;
  viewer.classList.add("viewer--closing");
  const transitions = viewer.getAnimations?.() ?? [];
  await Promise.allSettled(transitions.map((animation) => animation.finished));
  viewer.close();
  clearTransition();
  viewer.classList.remove("viewer--closing");
}

viewer.addEventListener("cancel", (event) => {
  event.preventDefault();
  closeViewer();
});

viewer.addEventListener("click", (event) => {
  if (viewer.classList.contains("viewer--closing")) return;
  const action = event.target.closest("[data-action]")?.dataset.action;
  if (event.target === viewer || action === "close") return closeViewer();
  if (action === "prev") showSlide(current - 1);
  if (action === "next") showSlide(current + 1);
  if (action === "zoom" || event.target === image) {
    setZoom(zoom.getAttribute("aria-pressed") === "false");
  }
});

viewer.addEventListener("keydown", (event) => {
  if (frame.classList.contains("viewer__frame--zoom") && event.target === frame) return;
  if (event.key === "ArrowRight") showSlide(current + 1);
  if (event.key === "ArrowLeft") showSlide(current - 1);
});
