// Add before registering the owning scene's paused GSAP timeline.
function addBentarLogoReveal(timeline, logo, start = 0) {
  if (!logo?.matches('img[data-bentar-logo-reveal]') || logo.closest('#bentar-credit')) {
    throw new Error('Target only a marked scene logo image, never the permanent credit.');
  }
  timeline.fromTo(logo,
    { clipPath: 'inset(0 100% 0 0)' },
    { clipPath: 'inset(0 0% 0 0)', duration: 0.32, ease: 'power3.out' },
    start);
}
