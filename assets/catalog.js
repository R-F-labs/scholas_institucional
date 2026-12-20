const products = [...document.querySelectorAll(".product")];
const filters = document.querySelector(".catalog-filter");
const choices = [
  "Todos",
  ...new Set(products.map((product) => product.dataset.category)),
];

function displayCategory(label) {
  for (const button of filters.children) {
    button.setAttribute("aria-pressed", button.textContent === label);
  }
  for (const product of products) {
    product.hidden = label !== "Todos" && product.dataset.category !== label;
  }
  for (const link of document.querySelectorAll(".portfolio__link")) {
    link.hidden = document.getElementById(link.hash.slice(1)).hidden;
  }
  const shown = products.filter((product) => !product.hidden).length;
  document.querySelector(".catalog-count").textContent =
    shown + (shown === 1 ? " produto" : " produtos");
}

for (const label of choices) {
  const option = document.createElement("button");
  option.type = "button";
  option.className = "catalog-filter__choice";
  option.textContent = label;
  option.setAttribute("aria-pressed", label === "Todos");
  option.addEventListener("click", () => displayCategory(label));
  filters.append(option);
}
function revealProduct(hash) {
  const product = products.find((item) => "#" + item.id === hash);
  if (!product?.hidden) return;
  displayCategory("Todos");
  product.scrollIntoView();
}

// O mesmo destino pode ser escolhido novamente depois de trocar o filtro.
document.addEventListener("click", (event) => {
  const link = event.target.closest('a[href^="#"]');
  if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
    revealProduct(link.hash);
  }
});
window.addEventListener("hashchange", () => revealProduct(location.hash));
