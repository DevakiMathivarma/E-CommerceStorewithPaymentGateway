// Minimal, tasteful effects (no frameworks)
document.addEventListener('click', e => {
  // Button ripple
  const btn = e.target.closest('.btn, .link');
  if(!btn) return;
  btn.style.transform = 'translateY(-1px) scale(0.99)';
  setTimeout(()=> btn.style.transform = '', 120);
});

// Reveal on scroll
const io = new IntersectionObserver((entries)=>{
  entries.forEach(en=>{
    if(en.isIntersecting){
      en.target.classList.add('pop-in');
      io.unobserve(en.target);
    }
  })
}, { threshold: .1 });

document.querySelectorAll('.card, .product').forEach(el => io.observe(el));
