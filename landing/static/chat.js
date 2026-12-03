// Widget del chatbot de Avalúo Express. Se construye solo: no necesita más HTML.
(function () {
  const historial = [];
  const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; };

  const boton = mk('button', 'fixed bottom-5 right-5 z-50 bg-emerald-800 text-white rounded-full shadow-lg px-5 py-3 font-medium hover:bg-emerald-700', '💬 Chatea con nosotros');
  const panel = mk('div', 'hidden fixed bottom-5 right-5 z-50 w-[92vw] max-w-sm h-[28rem] bg-white rounded-2xl shadow-2xl border border-neutral-200 flex flex-col overflow-hidden');
  const cab = mk('div', 'bg-emerald-800 text-white px-4 py-3 flex items-center justify-between');
  cab.append(mk('span', 'font-medium', 'Asistente Avalúo Express'));
  const cerrar = mk('button', 'text-white text-xl leading-none', '×'); cerrar.setAttribute('aria-label', 'Cerrar chat'); cab.append(cerrar);
  const caja = mk('div', 'flex-1 overflow-y-auto p-3 space-y-2 bg-neutral-50 text-sm');
  const fila = mk('div', 'p-3 border-t border-neutral-200 flex gap-2');
  const campo = mk('input', 'flex-1 border border-neutral-300 rounded-full px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-600');
  campo.placeholder = 'Escribe tu pregunta...'; campo.maxLength = 500;
  const enviar = mk('button', 'bg-emerald-800 text-white rounded-full px-4 py-2 text-sm font-medium hover:bg-emerald-700 disabled:opacity-60', 'Enviar');
  fila.append(campo, enviar); panel.append(cab, caja, fila);
  document.body.append(boton, panel);

  function pintar(rol, texto) {
    const cls = rol === 'usuario'
      ? 'ml-auto bg-emerald-800 text-white'
      : 'mr-auto bg-white border border-neutral-200 text-neutral-800';
    const b = mk('div', 'max-w-[85%] rounded-2xl px-3 py-2 whitespace-pre-wrap break-words ' + cls, texto);
    caja.append(b); caja.scrollTop = caja.scrollHeight; return b;
  }

  async function mandar() {
    const texto = campo.value.trim();
    if (!texto) return;
    campo.value = ''; enviar.disabled = true; campo.disabled = true;
    historial.push({ rol: 'usuario', texto }); pintar('usuario', texto);
    const espera = pintar('asistente', 'Escribiendo...');
    try {
      const r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensajes: historial }) });
      const j = await r.json().catch(() => ({}));
      const resp = j.respuesta || (r.status === 429 ? 'Estás escribiendo muy rápido. Espera un momento e inténtalo de nuevo.'
        : 'No pude responder. Escríbenos por WhatsApp.');
      espera.textContent = resp; historial.push({ rol: 'asistente', texto: resp });
    } catch (e) {
      espera.textContent = 'Sin conexión. Inténtalo de nuevo.';
      historial.pop();
    }
    enviar.disabled = false; campo.disabled = false; campo.focus(); caja.scrollTop = caja.scrollHeight;
  }

  const abrir = () => { panel.classList.remove('hidden'); boton.classList.add('hidden'); campo.focus(); };
  boton.onclick = abrir;
  cerrar.onclick = () => { panel.classList.add('hidden'); boton.classList.remove('hidden'); };
  enviar.onclick = mandar;
  campo.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); mandar(); } });
  pintar('asistente', '¡Hola! Soy el asistente de Avalúo Express. Puedo contarte el precio, los cupos disponibles y ayudarte a reservar tu visita. ¿En qué te ayudo?');
})();
