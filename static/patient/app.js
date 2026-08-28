(() => {
  const root = document.documentElement;
  const saved = (() => { try { return localStorage.getItem('smile_theme'); } catch (_) { return null; } })();
  root.dataset.theme = saved || root.dataset.theme || 'light';
  const toggle = document.getElementById('themeToggle');
  const sunPath = 'M12 3v2.2M12 18.8V21M21 12h-2.2M5.2 12H3M18.4 5.6l-1.55 1.55M7.15 16.85l-1.55 1.55M18.4 18.4l-1.55-1.55M7.15 7.15 5.6 5.6M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8Z';
  const moonPath = 'M20.5 15.2A8.5 8.5 0 0 1 8.8 3.5 8.5 8.5 0 1 0 20.5 15.2Z';
  const update = () => {
    if (!toggle) return;
    const path = toggle.querySelector('svg path');
    if (path) path.setAttribute('d', root.dataset.theme === 'dark' ? sunPath : moonPath);
  };
  update();
  toggle?.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('smile_theme', root.dataset.theme); } catch (_) {}
    update();
  });
  const mobile = document.getElementById('mobileToggle'), nav = document.getElementById('navLinks');
  mobile?.addEventListener('click', () => nav?.classList.toggle('open'));
  nav?.querySelectorAll('a').forEach(a => a.addEventListener('click', () => nav.classList.remove('open')));
  const targets = document.querySelectorAll('.reveal,.slide-left,.slide-right,.slide-up,.scale-in');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(entries => entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); io.unobserve(e.target); } }), {threshold:.12});
    targets.forEach(e => io.observe(e));
  } else targets.forEach(e => e.classList.add('visible'));
  document.querySelectorAll('.counter').forEach(counter => {
    const target = Number(counter.dataset.target || 0); let done = false;
    const animate = () => { if (done) return; done = true; const start=performance.now(), duration=1500; const frame=now => { const p=Math.min((now-start)/duration,1), eased=1-Math.pow(1-p,3); counter.textContent=Math.floor(target*eased).toLocaleString(); if(p<1) requestAnimationFrame(frame); }; requestAnimationFrame(frame); };
    if ('IntersectionObserver' in window) { const io=new IntersectionObserver(es=>{if(es[0].isIntersecting){animate();io.disconnect();}},{threshold:.35});io.observe(counter); } else animate();
  });
})();

// Booking form: loads clinics/services/dentists from the site and submits the request.
(() => {
  const form = document.getElementById('bookingForm');
  if (!form) return;
  const clinicSelect = document.getElementById('bookClinic');
  const serviceSelect = document.getElementById('bookService');
  const doctorSelect = document.getElementById('bookDoctor');
  const status = document.getElementById('bookingStatus');
  const params = new URLSearchParams(location.search);
  const preClinic = params.get('clinic');
  const preService = (params.get('service') || '').toLowerCase();

  const setStatus = (text, tone) => {
    status.textContent = text;
    status.style.color = tone === 'error' ? '#b3261e' : tone === 'success' ? 'var(--accent)' : '';
  };

  const loadDoctors = (clinicId) => {
    let url = '/api/doctors';
    if (clinicId) url += `?clinic_id=${encodeURIComponent(clinicId)}`;
    fetch(url).then(r => r.json()).then(doctors => {
      doctorSelect.innerHTML = '<option value="">No preference</option>';
      doctors.forEach(d => {
        const opt = document.createElement('option');
        opt.value = d.id;
        opt.textContent = `${d.name} — ${d.specialization}`;
        doctorSelect.appendChild(opt);
      });
    }).catch(() => {});
  };

  fetch('/api/clinics').then(r => r.json()).then(clinics => {
    clinicSelect.innerHTML = '<option value="">Select a clinic</option>';
    clinics.forEach(c => {
      const opt = document.createElement('option');
      opt.value = c.id;
      opt.textContent = c.name;
      if (preClinic && String(c.id) === preClinic) opt.selected = true;
      clinicSelect.appendChild(opt);
    });
    loadDoctors(clinicSelect.value);
  }).catch(() => setStatus('Unable to load clinics right now. Please call us instead.', 'error'));

  fetch('/api/services').then(r => r.json()).then(services => {
    serviceSelect.innerHTML = '<option value="">Select a service</option>';
    services.forEach(s => {
      const opt = document.createElement('option');
      opt.value = s.id;
      opt.textContent = `${s.name} — ${s.formatted_price}`;
      if (preService && s.name.toLowerCase() === preService) opt.selected = true;
      serviceSelect.appendChild(opt);
    });
  }).catch(() => {});

  clinicSelect.addEventListener('change', () => loadDoctors(clinicSelect.value));

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (!clinicSelect.value) { setStatus('Please choose a clinic.', 'error'); return; }
    setStatus('Sending your request…');
    const payload = {
      patient_name: document.getElementById('bookName').value.trim(),
      patient_phone: document.getElementById('bookPhone').value.trim(),
      clinic_id: clinicSelect.value,
      service_id: serviceSelect.value || null,
      doctor_id: doctorSelect.value || null,
      appointment_date: document.getElementById('bookDate').value,
      appointment_time: document.getElementById('bookTime').value,
      notes: document.getElementById('bookNotes').value.trim(),
    };
    fetch('/api/appointments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }).then(async r => {
      const data = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
      setStatus('Thank you — your appointment request has been received. Our team will contact you to confirm.', 'success');
      form.reset();
      loadDoctors('');
    }).catch(err => setStatus(err.message || 'We could not send your request. Please call us instead.', 'error'));
  });
})();

// Contact form: submits messages to the front desk.
(() => {
  const form = document.getElementById('contactForm');
  if (!form) return;
  const status = document.getElementById('contactStatus');
  const setStatus = (text, tone) => {
    status.textContent = text;
    status.style.color = tone === 'error' ? '#b3261e' : tone === 'success' ? 'var(--accent)' : '';
  };
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    setStatus('Sending your message…');
    const payload = {
      name: document.getElementById('conName').value.trim(),
      email: document.getElementById('conEmail').value.trim(),
      phone: document.getElementById('conPhone').value.trim(),
      subject: document.getElementById('conSubject').value.trim(),
      message: document.getElementById('conMessage').value.trim(),
    };
    fetch('/api/contact', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }).then(async r => {
      const data = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
      setStatus('Thank you — your message has been sent. We will be in touch soon.', 'success');
      form.reset();
    }).catch(() => setStatus('We could not send your message. Please call us instead.', 'error'));
  });
})();


// Homepage sliders
function initHomeSliders(){
  document.querySelectorAll('[data-slider]').forEach(track=>{
    const name=track.dataset.slider;
    const prev=document.querySelector(`[data-slider-prev="${name}"]`);
    const next=document.querySelector(`[data-slider-next="${name}"]`);
    if(!prev||!next)return;
    const step=()=>{const first=track.firstElementChild;if(!first)return track.clientWidth;const cs=getComputedStyle(track);return first.getBoundingClientRect().width+(parseFloat(cs.columnGap||cs.gap)||0);};
    const update=()=>{const max=Math.max(0,track.scrollWidth-track.clientWidth-2);prev.disabled=track.scrollLeft<=2;next.disabled=track.scrollLeft>=max;};
    prev.addEventListener('click',()=>track.scrollBy({left:-step(),behavior:'smooth'}));
    next.addEventListener('click',()=>track.scrollBy({left:step(),behavior:'smooth'}));
    track.addEventListener('scroll',update,{passive:true});window.addEventListener('resize',update);update();
  });
}
document.addEventListener('DOMContentLoaded',initHomeSliders);
