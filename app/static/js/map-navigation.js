const mapSection = document.querySelector('#map[data-scroll-to-map="true"]');

if (mapSection) {
  window.location.hash = mapSection.id;
}
