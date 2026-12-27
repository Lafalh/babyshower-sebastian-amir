/* ================================================================
   REFRESCO AUTOMÁTICO DE LOS PANELES ("En vivo")
   Adaptado del sistema de XV años al tema Pokémon Bosque / Pasto.
   ================================================================ */
(function () {
  const CSS = `
  .en-vivo{
    display:inline-flex; align-items:center; gap:7px;
    font-family:"Jersey 10", ui-monospace, monospace; font-size:1.15rem;
    color:#263B27; padding:4px 12px 4px 10px;
    background:#FFFDF4; border:0; white-space:nowrap;
    box-shadow:0 -3px 0 #263B27, 0 3px 0 #263B27, -3px 0 0 #263B27, 3px 0 0 #263B27;
  }
  .en-vivo .punto{
    width:10px; height:10px; background:#3E9B5C;
    animation:en-vivo-pulso 2s steps(2) infinite; flex:0 0 auto;
  }
  .en-vivo.actualizando .punto{ background:#E6B930; animation:none; }
  .en-vivo.error{ color:#A3352F; background:#FDECEA; }
  .en-vivo.error .punto{ background:#A3352F; animation:none; }
  .en-vivo.pausa .punto{ background:#9AA89B; animation:none; }
  @keyframes en-vivo-pulso{ 50%{ opacity:.35; } }
  @media (prefers-reduced-motion: reduce){ .en-vivo .punto{ animation:none; } }`;

  function hace(seg) {
    if (seg < 5) return "justo ahora";
    if (seg < 60) return `hace ${seg} s`;
    const min = Math.floor(seg / 60);
    return `hace ${min} min`;
  }

  window.EnVivo = {
    iniciar({ contenedor, actualizar, pausar = () => false, cada = 20 }) {
      if (!document.getElementById("css-en-vivo")) {
        const st = document.createElement("style");
        st.id = "css-en-vivo";
        st.textContent = CSS;
        document.head.appendChild(st);
      }
      const ind = document.createElement("span");
      ind.className = "en-vivo";
      ind.setAttribute("role", "status");
      ind.innerHTML = '<span class="punto" aria-hidden="true"></span><span class="txt">En vivo</span>';
      if (contenedor) contenedor.appendChild(ind);
      const txt = ind.querySelector(".txt");

      let ultima = Date.now(), ocupado = false, fallo = false;

      function pintar() {
        ind.classList.toggle("error", fallo);
        if (fallo) { txt.textContent = "Sin conexión · reintentando"; return; }
        if (!ultima) { txt.textContent = "En vivo"; return; }
        const pausado = document.hidden || pausar();
        ind.classList.toggle("pausa", !!pausado && !ocupado);
        txt.textContent = `En vivo · ${hace(Math.round((Date.now() - ultima) / 1000))}`;
      }

      async function tic(forzar) {
        if (ocupado) return;
        if (!forzar && (document.hidden || pausar())) { pintar(); return; }
        if (!forzar && Date.now() - ultima < cada * 1000) { pintar(); return; }
        ocupado = true;
        ind.classList.add("actualizando");
        try { await actualizar(); ultima = Date.now(); fallo = false; }
        catch (e) { fallo = true; ultima = Date.now(); console.warn("Refresco automático:", e); }
        finally { ocupado = false; ind.classList.remove("actualizando"); pintar(); }
      }

      setInterval(() => tic(false), 1000);
      document.addEventListener("visibilitychange", () => { if (!document.hidden) tic(false); });
      return {
        marcar() { ultima = Date.now(); fallo = false; pintar(); },
        ahora() { return tic(true); }
      };
    }
  };
})();
