(() => {
  const root = document.querySelector(".travel-map");
  if (!root) return;

  const map = root.querySelector(".travel-map__canvas");
  const land = map.querySelector("svg");
  const label = map.querySelector(".travel-map__label");
  const views = root.querySelectorAll("[data-view]");
  const points = [...map.querySelectorAll(".travel-map__point")];

  // Use the card's swatches clockwise, with the same proportions as its strip.
  function wheel(colors) {
    const total = colors.reduce((sum, color) => sum + color.weight, 0);
    let end = 0;
    const slices = colors.map(color => {
      end += color.weight;
      return color.hex + " 0 " + (100 * end / total) + "%";
    });
    return "conic-gradient(" + slices.join(", ") + ")";
  }

  // Use the same Kavrayskiy VII projection for countries, pins and coastlines.
  const { width, height } = land.viewBox.baseVal;
  function project(lat, lon) {
    return { x: .5 + lon / 360 * Math.sqrt(1 - lat * lat / 10800), y: .5 - lat / 180 };
  }

  const places = points.map(point => {
    const { lat, lon, palette } = point.dataset;
    const colors = JSON.parse(palette);
    if (colors?.length) point.style.setProperty("--wheel", wheel(colors));
    return { point, ...project(lat, lon) };
  });

  const names = map.querySelector(".travel-map__countries");
  const countries = JSON.parse(names.dataset.labels).map(([name, lat, lon, minZoom]) => {
    const node = document.createElement("span");
    node.textContent = name;
    names.append(node);
    return { node, minZoom, ...project(lat, lon) };
  });
  root.hidden = false;
  countries.forEach(c => { c.halfWidth = c.node.offsetWidth / 2; });

  let current;
  function close() {
    if (current) current.classList.remove("is-active");
    current = null;
    label.hidden = true;
  }

  // Camera centre and side length, expressed as fractions of the full map.
  const controls = root.querySelector(".travel-map__zoom");
  const zoomIn = controls.querySelector('[data-zoom="in"]');
  const zoomOut = controls.querySelector('[data-zoom="out"]');
  const minSize = 1 / 24;
  const clamp = (value, min, max) => Math.max(min, Math.min(value, max));
  let cx, cy, size, zoomStep;
  const limitCenter = c => clamp(c, size / 2, 1 - size / 2);

  function pan(x, y) {
    cx = limitCenter(x);
    cy = limitCenter(y);
    render();
  }

  function render() {
    close();
    // Retain the chosen centre when zooming out to the whole world and back.
    const left = limitCenter(cx) - size / 2, top = limitCenter(cy) - size / 2;
    const { width: w, height: h } = map.getBoundingClientRect();
    const controlLeft = controls.offsetLeft, controlBottom = controls.offsetTop + controls.offsetHeight;
    land.setAttribute("viewBox", [left * width, top * height, size * width, size * height].join(" "));
    map.classList.toggle("is-zoomed", size <= .5);
    map.classList.toggle("can-pan", size < 1);
    const diameter = clamp(9 + 2 / size, 12, w < 360 ? 16 : 20);
    map.style.setProperty("--disc", diameter + "px");
    zoomOut.disabled = size >= 1;
    zoomIn.disabled = size <= minSize;

    const occupied = [];
    for (const { point, x, y } of places) {
      const px = (x - left) / size, py = (y - top) / size;
      point.hidden = px < 0 || px > 1 || py < 0 || py > 1;
      if (point.hidden) continue;
      point.style.left = px * 100 + "%";
      point.style.top = py * 100 + "%";
      occupied.push({ x: px * w, y: py * h, halfWidth: diameter / 2 + 2 });
    }

    // At the same zoom, small screens have less space for secondary labels.
    const labelZoom = clamp(w / 535, .7, 1) / size;
    for (const country of countries) {
      const { node, minZoom, halfWidth } = country;
      const x = (country.x - left) / size * w;
      const y = (country.y - top) / size * h;
      if (minZoom > labelZoom || x < halfWidth || x > w - halfWidth || y < 0 || y > h) {
        if (!node.hidden) node.hidden = true;
        continue;
      }
      const row = [y, y + 5, y - 5, y + 11, y - 11, y + 21, y - 21].find(r =>
        r >= 9 && r <= h - 9 && (r > controlBottom + 10 || x + halfWidth < controlLeft - 5) &&
        !occupied.some(b =>
          Math.abs(x - b.x) < halfWidth + b.halfWidth + 6 && Math.abs(r - b.y) < 20));
      node.hidden = row === undefined;
      if (row === undefined) continue;
      node.style.left = x + "px";
      node.style.top = row + "px";
      occupied.push({ x, y: row, halfWidth });
    }
  }

  function setView(button) {
    const region = button.dataset.view;
    const visible = places.filter(p => !region || p.point.dataset.continent === region);
    const xs = visible.map(p => p.x), ys = visible.map(p => p.y);
    const west = Math.min(...xs), east = Math.max(...xs);
    const north = Math.min(...ys), south = Math.max(...ys);
    cx = (west + east) / 2;
    cy = (north + south) / 2;
    zoomStep = region ? 1.25 : 1.5;
    // Start World at 1.5× unless a wider view is needed to fit all albums.
    size = Math.min(1, Math.max(region ? .09 : 2 / 3, 1.35 * (east - west), 1.35 * (south - north)));
    views.forEach(view => view.setAttribute("aria-pressed", view === button));
    render();
  }

  function zoom(factor) {
    size = clamp(size / factor, minSize, 1);
    render();
  }

  views.forEach(button => button.addEventListener("click", () => setView(button)));
  zoomIn.addEventListener("click", () => zoom(zoomStep));
  zoomOut.addEventListener("click", () => zoom(1 / zoomStep));
  setView(views[0]);
  new ResizeObserver(render).observe(map);

  map.addEventListener("keydown", event => {
    if (event.target !== map || event.metaKey || event.ctrlKey || event.altKey) return;
    const x = limitCenter(cx), y = limitCenter(cy);
    switch (event.key) {
      case "ArrowLeft": pan(x - size / 8, y); break;
      case "ArrowRight": pan(x + size / 8, y); break;
      case "ArrowUp": pan(x, y - size / 8); break;
      case "ArrowDown": pan(x, y + size / 8); break;
      case "+": case "=": return zoomIn.click();
      case "-": return zoomOut.click();
      default: return;
    }
    event.preventDefault();
  });

  function show(point, nearby = []) {
    close();
    current = point;
    point.classList.add("is-active");
    label.textContent = point.ariaLabel;
    if (nearby.length) {
      label.replaceChildren(...nearby.map(place => {
        const link = document.createElement("a");
        link.href = place.href;
        link.textContent = place.ariaLabel;
        link.style.setProperty("--wheel", place.style.getPropertyValue("--wheel"));
        return link;
      }));
    }
    label.hidden = false;
    const half = label.offsetWidth / 2;
    const x = Math.max(half, Math.min(point.offsetLeft, map.clientWidth - half));
    label.style.left = x + "px";
    label.style.top = (point.offsetTop < label.offsetHeight + 18
      ? point.offsetTop + 18
      : point.offsetTop - label.offsetHeight - 18) + "px";
  }

  // Hit areas overlap on the world map. Keep the closest link on top.
  function nearest(event, radius) {
    const bounds = map.getBoundingClientRect();
    const x = event.clientX - bounds.left;
    const y = event.clientY - bounds.top;
    const distance = p => Math.hypot(p.offsetLeft - x, p.offsetTop - y);
    return points.filter(p => !p.hidden && distance(p) <= radius)
      .sort((a, b) => distance(a) - distance(b));
  }

  // Use the map centre if a trackpad gesture omits the cursor coordinates.
  function relative(value, origin, length) {
    return Number.isFinite(value) ? (value - origin) / length - .5 : 0;
  }

  // Keep the same map location under the moving midpoint of the two fingers.
  function anchorAt(x, y) {
    const bounds = map.getBoundingClientRect();
    return {
      bounds, size,
      x: limitCenter(cx) + relative(x, bounds.left, bounds.width) * size,
      y: limitCenter(cy) + relative(y, bounds.top, bounds.height) * size
    };
  }

  function moveAnchor(anchor, x, y, scale) {
    const { left, top, width, height } = anchor.bounds;
    size = clamp(anchor.size / scale, minSize, 1);
    pan(anchor.x - relative(x, left, width) * size,
        anchor.y - relative(y, top, height) * size);
  }

  const pointers = new Map();
  let start, dragged = false;
  function gesture() {
    const [a, b = a] = pointers.values();
    return {
      x: (a.clientX + b.clientX) / 2,
      y: (a.clientY + b.clientY) / 2,
      distance: Math.max(1, Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY))
    };
  }

  // Re-anchor when a finger joins or lifts to avoid a jump back to the old centre.
  function resetGesture() {
    if (!pointers.size) {
      map.classList.remove("is-dragging");
      return;
    }
    start = gesture();
    start.anchor = anchorAt(start.x, start.y);
  }

  map.addEventListener("dragstart", event => event.preventDefault());
  map.addEventListener("pointerdown", event => {
    if (!pointers.size) dragged = false;
    if (event.button !== 0 || label.contains(event.target) || pointers.size >= 2) return;
    pointers.set(event.pointerId, event);
    if (pointers.size === 2) {
      dragged = true;
      close();
    }
    resetGesture();
  });
  map.addEventListener("pointermove", event => {
    if (pointers.has(event.pointerId)) {
      pointers.set(event.pointerId, event);
      const { x, y, distance } = gesture();
      if (!dragged) {
        if (Math.hypot(x - start.x, y - start.y) < 5) return;
        // Touch pointers already have implicit capture on their initial target.
        if (event.pointerType === "mouse") map.setPointerCapture(event.pointerId);
        map.classList.add("is-dragging");
        dragged = true;
      }
      moveAnchor(start.anchor, x, y, distance / start.distance);
      return;
    }
    if (pointers.size || event.pointerType !== "mouse" || label.contains(event.target)) return;
    const [point] = nearest(event, 14);
    if (point && point !== current) show(point);
    if (!point && current) close();
  });
  function endPointer(event) {
    if (pointers.delete(event.pointerId)) resetGesture();
  }
  window.addEventListener("pointerup", endPointer);
  window.addEventListener("pointercancel", endPointer);
  map.addEventListener("pointerleave", event => {
    if (event.pointerType === "mouse") close();
  });

  // Trackpads send two-finger swipes as wheel deltas and pinches as Ctrl+wheel.
  map.addEventListener("wheel", event => {
    if (event.ctrlKey) {
      event.preventDefault();
      const anchor = anchorAt(event.clientX, event.clientY);
      moveAnchor(anchor, event.clientX, event.clientY, Math.exp(-event.deltaY / 100));
      return;
    }
    if (event.deltaMode !== 0 || size === 1) return;
    const x = limitCenter(cx), y = limitCenter(cy);
    const bounds = map.getBoundingClientRect();
    const nextX = limitCenter(x + event.deltaX * size / bounds.width);
    const nextY = limitCenter(y + event.deltaY * size / bounds.height);
    // Let the page continue scrolling when the map reaches its edge.
    if (nextX === x && nextY === y) return;
    event.preventDefault();
    pan(nextX, nextY);
  }, { passive: false });

  // Safari on macOS reports trackpad pinches as gesture events instead.
  let trackpad;
  map.addEventListener("gesturestart", event => {
    event.preventDefault();
    if (!pointers.size) trackpad = anchorAt(event.clientX, event.clientY);
  });
  map.addEventListener("gesturechange", event => {
    event.preventDefault();
    if (trackpad && !pointers.size && event.scale > 0) {
      moveAnchor(trackpad, event.clientX, event.clientY, event.scale);
    }
  });
  map.addEventListener("gestureend", () => { trackpad = null; });

  // A tap offers the albums under the finger before following a link.
  let touch = false;
  document.addEventListener("pointerdown", event => {
    touch = event.pointerType !== "mouse";
    if (!map.contains(event.target)) close();
  });
  map.addEventListener("click", event => {
    if (dragged && event.detail) return event.preventDefault();
    if (label.contains(event.target) || !event.detail || !touch) return;
    const nearby = nearest(event, 24);
    if (!nearby.length) return close();
    event.preventDefault();
    show(nearby[0], nearby);
  });
  map.addEventListener("focusin", event => {
    if (points.includes(event.target) && event.target.matches(":focus-visible")) show(event.target);
  });
  map.addEventListener("focusout", event => {
    if (!map.contains(event.relatedTarget)) close();
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") close();
  });
})();
