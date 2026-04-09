/* ============================================================
   Hotel Management — Main JavaScript
   ============================================================ */

document.addEventListener('DOMContentLoaded', function () {

  /* ---- Scroll-to-top button ---- */
  const scrollBtn = document.getElementById('scrollTop');
  if (scrollBtn) {
    window.addEventListener('scroll', function () {
      scrollBtn.classList.toggle('visible', window.scrollY > 300);
    });
    scrollBtn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  /* ---- Auto-dismiss alerts after 4 s ---- */
  document.querySelectorAll('.alert').forEach(function (alert) {
    setTimeout(function () {
      alert.style.transition = 'opacity .5s';
      alert.style.opacity = '0';
      setTimeout(function () { alert.remove(); }, 500);
    }, 4000);
  });

  /* ---- Booking form: date validation & price preview ---- */
  const checkIn  = document.getElementById('check_in');
  const checkOut = document.getElementById('check_out');
  const roomSel  = document.getElementById('room_id');
  const preview  = document.getElementById('price_preview');

  function updatePricePreview() {
    if (!checkIn || !checkOut || !roomSel || !preview) return;

    const inDate  = new Date(checkIn.value);
    const outDate = new Date(checkOut.value);
    const pricePerNight = parseFloat(roomSel.options[roomSel.selectedIndex]?.dataset?.price || 0);

    if (!checkIn.value || !checkOut.value || isNaN(inDate) || isNaN(outDate)) {
      preview.textContent = '';
      return;
    }

    if (outDate <= inDate) {
      preview.textContent = '⚠ Check-out must be after check-in.';
      preview.className = 'text-danger mt-1 small';
      return;
    }

    const nights = Math.round((outDate - inDate) / (1000 * 60 * 60 * 24));
    const total  = nights * pricePerNight;
    preview.textContent = nights + ' night(s) × $' + pricePerNight + ' = $' + total.toFixed(2);
    preview.className = 'text-success mt-1 small fw-bold';
  }

  /* Set min date for check-in to today */
  if (checkIn) {
    const today = new Date().toISOString().split('T')[0];
    checkIn.min = today;
    checkIn.addEventListener('change', function () {
      if (checkOut) checkOut.min = checkIn.value;
      updatePricePreview();
    });
  }
  if (checkOut) checkOut.addEventListener('change', updatePricePreview);
  if (roomSel)  roomSel.addEventListener('change', updatePricePreview);

  /* ---- Navbar active link ---- */
  const currentPath = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(function (link) {
    const href = link.getAttribute('href');
    if (href && href !== '/' && currentPath.startsWith(href)) {
      link.classList.add('active');
    } else if (href === '/' && currentPath === '/') {
      link.classList.add('active');
    }
  });

  /* ---- Animate numbers (stats section) ---- */
  function animateCounter(el) {
    const target = parseInt(el.dataset.target, 10);
    const duration = 1500;
    const step = Math.ceil(target / (duration / 16));
    let current = 0;
    const timer = setInterval(function () {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString() + (el.dataset.suffix || '');
      if (current >= target) clearInterval(timer);
    }, 16);
  }

  const counterEls = document.querySelectorAll('.counter-num');
  if (counterEls.length > 0) {
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting && !entry.target.dataset.animated) {
          entry.target.dataset.animated = 'true';
          animateCounter(entry.target);
        }
      });
    }, { threshold: 0.5 });
    counterEls.forEach(function (el) { observer.observe(el); });
  }

  /* ---- Confirm delete ---- */
  document.querySelectorAll('.btn-delete-confirm').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      if (!confirm('Are you sure you want to delete this item?')) {
        e.preventDefault();
      }
    });
  });

  /* ---- Room filter (rooms page) ---- */
  const filterBtns = document.querySelectorAll('.filter-btn');
  const roomCards  = document.querySelectorAll('.room-item');
  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      filterBtns.forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      const filter = btn.dataset.filter;
      roomCards.forEach(function (card) {
        if (filter === 'all' || card.dataset.type === filter) {
          card.style.display = '';
        } else {
          card.style.display = 'none';
        }
      });
    });
  });

});
