// The links still open full-size images if modal dialogs are unavailable.
(() => {
  const viewer = document.querySelector(".travel-viewer");
  if (!viewer || !viewer.showModal) return;

  const links = [...document.querySelectorAll(".travel-frame > a")];
  const image = viewer.querySelector("img");
  const prev = viewer.querySelector(".travel-prev");
  const next = viewer.querySelector(".travel-next");
  const count = viewer.querySelector("div");
  let current = 0;

  function show(index) {
    current = (index + links.length) % links.length;
    image.alt = links[current].querySelector("img").alt;
    image.src = links[current].href;
    count.textContent = (current + 1) + " / " + links.length;
  }

  links.forEach((link, index) => {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      show(index);
      viewer.showModal();
    });
  });

  prev.hidden = next.hidden = links.length < 2;
  prev.addEventListener("click", () => show(current - 1));
  next.addEventListener("click", () => show(current + 1));
  viewer.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft") show(current - 1);
    if (event.key === "ArrowRight") show(current + 1);
  });
  viewer.querySelector(".travel-close").addEventListener("click", () => viewer.close());
  image.addEventListener("click", () => viewer.close());
  viewer.addEventListener("close", () => image.removeAttribute("src"));
})();
