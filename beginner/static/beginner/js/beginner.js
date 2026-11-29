document.addEventListener("DOMContentLoaded", () => {
  const items = document.querySelectorAll(".b-fade");
  if (!("IntersectionObserver" in window)) {
    items.forEach((el) => el.classList.add("b-visible"));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("b-visible");
        io.unobserve(entry.target);
      }
    });
  }, { threshold: 0.15 });
  items.forEach((el) => io.observe(el));
});
