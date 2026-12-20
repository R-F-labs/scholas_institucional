const menu = document.querySelector(".nav__toggle");
const links = document.querySelector(".nav__links");
function showMenu(open) {
  links.classList.toggle("nav__links--open", open);
  menu.setAttribute("aria-expanded", open);
  menu.textContent = open ? "Fechar" : "Menu";
}
menu.onclick = () => showMenu(menu.getAttribute("aria-expanded") !== "true");
links.onclick = () => showMenu(false);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && links.classList.contains("nav__links--open")) {
    showMenu(false);
    menu.focus();
  }
});
