const menu = document.querySelector(".nav__toggle");
const links = document.querySelector(".nav__links");
const mobile = matchMedia("(max-width: 740px)");

function showMenu(open) {
  links.classList.toggle("nav__links--open", open);
  menu.setAttribute("aria-expanded", open);
  menu.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
}

menu.addEventListener("click", () => showMenu(menu.getAttribute("aria-expanded") !== "true"));
mobile.addEventListener("change", () => showMenu(false));
document.addEventListener("click", (event) => {
  if (!menu.contains(event.target)) showMenu(false);
});
document.addEventListener("focusin", (event) => {
  if (!event.target.closest(".nav")) showMenu(false);
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && links.classList.contains("nav__links--open")) {
    showMenu(false);
    menu.focus();
  }
});
