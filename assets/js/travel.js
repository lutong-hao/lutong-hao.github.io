// The links still open full-size images if modal dialogs are unavailable.
(() => {
  const viewer = document.querySelector(".travel-viewer");
  if (!viewer || !viewer.showModal) return;

  // Keepsakes open independently of the city or museum photo sequence.
  document.querySelectorAll(".travel-surprise-trigger").forEach(trigger => {
    const surprise = document.getElementById(trigger.getAttribute("aria-controls"));
    trigger.hidden = false;
    trigger.addEventListener("click", () => surprise.showModal());
    surprise.addEventListener("click", event => {
      if (event.target === surprise) surprise.close();
    });
    surprise.addEventListener("close", () => {
      surprise.querySelector("details").open = false;
      surprise.scrollTop = 0;
    });
  });

  const links = [...document.querySelectorAll(".travel-frame > a, .fencing-wall > a")];
  const image = viewer.querySelector("img");
  const prev = viewer.querySelector(".travel-prev");
  const next = viewer.querySelector(".travel-next");
  const count = viewer.querySelector("div");
  const caption = viewer.querySelector(".travel-viewer__caption");
  let current = 0;

  function show(index) {
    current = (index + links.length) % links.length;
    const preview = links[current].querySelector("img");
    image.alt = preview.alt;
    image.style.filter = preview.style.filter;
    const ratio = preview.getAttribute("width") / preview.getAttribute("height");
    image.parentElement.style.setProperty("--ratio", ratio);
    const rotation = preview.style.getPropertyValue("--rotation");
    // Enlarge just enough to keep the rotated corners outside the photo.
    const radians = Math.abs(parseFloat(rotation) || 0) * Math.PI / 180;
    const scale = Math.cos(radians) + Math.sin(radians) * Math.max(ratio, 1 / ratio);
    image.style.transform = rotation
      ? `rotate(${rotation}) scale(${scale})`
      : links[current].style.getPropertyValue("--correction");
    image.src = links[current].href;
    if (caption) {
      const lines = links[current].parentElement.querySelectorAll("figcaption > *");
      caption.textContent = Array.from(lines, line => line.textContent.trim()).join(" · ");
    }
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
