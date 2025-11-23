const faders = document.querySelectorAll('.fade-in-section');

const appearOnScroll = new IntersectionObserver(
  (entries, observer) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target); // Only fire once per element
      }
    });
  },
  { threshold: 0.15 }
);

faders.forEach(section => {
  appearOnScroll.observe(section);
});