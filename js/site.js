(function () {
    const lightbox = document.getElementById("lightbox");
    if (!lightbox) return;

    const imgEl = lightbox.querySelector(".lightbox-image");
    const captionEl = lightbox.querySelector(".lightbox-caption");
    const closeBtn = lightbox.querySelector(".lightbox-close");
    const prevBtn = lightbox.querySelector(".lightbox-prev");
    const nextBtn = lightbox.querySelector(".lightbox-next");

    const images = Array.from(document.querySelectorAll("[data-lightbox]"));
    let index = 0;
    let lastFocused = null;

    function show(i) {
        if (!images.length) return;
        index = (i + images.length) % images.length;
        const el = images[index];
        imgEl.src = el.getAttribute("src");
        imgEl.alt = el.getAttribute("alt") || "";
        captionEl.textContent = el.getAttribute("alt") || "";
    }

    function open(fromEl) {
        const pos = images.indexOf(fromEl);
        if (pos === -1) return;
        lastFocused = document.activeElement;
        show(pos);
        lightbox.hidden = false;
        document.body.style.overflow = "hidden";
        closeBtn.focus();
    }

    function close() {
        lightbox.hidden = true;
        document.body.style.overflow = "";
        if (lastFocused && typeof lastFocused.focus === "function") {
            lastFocused.focus();
        }
    }

    images.forEach((el) => {
        el.addEventListener("click", () => open(el));
    });

    closeBtn.addEventListener("click", close);
    prevBtn.addEventListener("click", () => show(index - 1));
    nextBtn.addEventListener("click", () => show(index + 1));

    lightbox.addEventListener("click", (e) => {
        if (e.target === lightbox) close();
    });

    document.addEventListener("keydown", (e) => {
        if (lightbox.hidden) return;
        if (e.key === "Escape") close();
        if (e.key === "ArrowLeft") show(index - 1);
        if (e.key === "ArrowRight") show(index + 1);
    });
})();