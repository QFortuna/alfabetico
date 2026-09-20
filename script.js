(function () {
  "use strict";

  const LETTERE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");
  const CX = 300, CY = 300;
  const R_ESTERNO = 275; // punta delle lettere 1-12
  const R_VITA = 185;    // vertici condivisi fra celle vicine
  const R_INTERNO = 90;  // punta delle lettere 13-24 / bordo del centro

  function punto(raggio, gradi) {
    const rad = (gradi - 0) * Math.PI / 180;
    return { x: CX + raggio * Math.sin(rad), y: CY - raggio * Math.cos(rad) };
  }

  function centroide(pti) {
    const x = pti.reduce((s, p) => s + p.x, 0) / pti.length;
    const y = pti.reduce((s, p) => s + p.y, 0) / pti.length;
    return { x, y };
  }

  function versoPoints(pti) {
    return pti.map(p => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  }

  // costruisce le 26 celle: 12 punte esterne (1-12), 12 punte interne (13-24)
  // abbinate una a una alle esterne (ora h <-> h+12), e la coppia centrale 25-26.
  const celle = [];

  for (let h = 1; h <= 12; h++) {
    const angoloPunta = h * 30;
    const angoloSinistro = (h - 1) * 30 + 15;
    const angoloDestro = h * 30 + 15;

    const puntaEsterna = punto(R_ESTERNO, angoloPunta);
    const vSx = punto(R_VITA, angoloSinistro);
    const vDx = punto(R_VITA, angoloDestro);
    const puntaInterna = punto(R_INTERNO, angoloPunta);

    const letteraEsterna = LETTERE[h - 1];
    const letteraInterna = LETTERE[h - 1 + 12];

    const poligonoEsterno = [puntaEsterna, vSx, vDx];
    const poligonoInterno = [puntaInterna, vSx, vDx];

    celle.push({
      id: "cella-" + letteraEsterna,
      tipo: "esterna",
      lettera: letteraEsterna,
      numero: h,
      ora: h,
      abbinata: letteraInterna,
      punti: poligonoEsterno,
      etichetta: centroide([puntaEsterna, puntaEsterna, vSx, vDx]),
    });

    celle.push({
      id: "cella-" + letteraInterna,
      tipo: "interna",
      lettera: letteraInterna,
      numero: h + 12,
      ora: h,
      abbinata: letteraEsterna,
      punti: poligonoInterno,
      etichetta: centroide([puntaInterna, vSx, vDx]),
    });
  }

  // il piccolo dodecagono centrale (raggio R_INTERNO) diviso in due meta': Y sopra, Z sotto.
  const oreAlto = [9, 10, 11, 12, 1, 2, 3];
  const oreBasso = [3, 4, 5, 6, 7, 8, 9];
  const puntiAlto = oreAlto.map(h => punto(R_INTERNO, h * 30));
  const puntiBasso = oreBasso.map(h => punto(R_INTERNO, h * 30));

  celle.push({
    id: "cella-Y",
    tipo: "centro",
    lettera: "Y",
    numero: 25,
    punti: puntiAlto,
    etichetta: centroide(puntiAlto),
  });
  celle.push({
    id: "cella-Z",
    tipo: "centro",
    lettera: "Z",
    numero: 26,
    punti: puntiBasso,
    etichetta: centroide(puntiBasso),
  });

  // --- disegno SVG ---
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.getElementById("figura");

  function creaEl(tag, attrs) {
    const el = document.createElementNS(NS, tag);
    for (const k in attrs) el.setAttribute(k, attrs[k]);
    return el;
  }

  const mappaCelle = {};

  celle.forEach(c => {
    const poligono = creaEl("polygon", {
      points: versoPoints(c.punti),
      class: "cella " + c.tipo,
      tabindex: "0",
      role: "button",
      "aria-label": `${c.lettera}, ${c.numero}`,
    });
    poligono.dataset.lettera = c.lettera;
    svg.appendChild(poligono);
    c.el = poligono;
    mappaCelle[c.lettera] = c;

    const dimGrande = c.tipo === "centro" ? 30 : 26;
    const testoLettera = creaEl("text", {
      x: c.etichetta.x,
      y: c.etichetta.y,
      class: "etichetta",
      "font-size": dimGrande,
      "text-anchor": "middle",
      "dominant-baseline": "middle",
    });
    testoLettera.textContent = c.lettera;
    svg.appendChild(testoLettera);

    const testoNumero = creaEl("text", {
      x: c.etichetta.x + dimGrande * 0.55,
      y: c.etichetta.y - dimGrande * 0.45,
      class: "numero",
      "font-size": dimGrande * 0.4,
      "text-anchor": "middle",
      "dominant-baseline": "middle",
    });
    testoNumero.textContent = c.numero;
    svg.appendChild(testoNumero);
  });

  // --- interazione ---
  const pannello = document.getElementById("pannello");
  let attiva = null;

  function descrivi(c) {
    if (c.tipo === "esterna") {
      return `Come le ore ${c.ora} sul quadrante. La sua metà interna è ${c.abbinata} (${c.numero + 12}).`;
    }
    if (c.tipo === "interna") {
      return `Abbinata alle ore ${c.ora}: la punta esterna è ${c.abbinata} (${c.ora}).`;
    }
    return "Coppia centrale: Y e Z sono le uniche due lettere senza un'ora, unite al centro della ruota.";
  }

  function seleziona(c) {
    if (attiva) attiva.el.classList.remove("attiva");
    attiva = c;
    c.el.classList.add("attiva");

    pannello.innerHTML = `
      <p class="grande">${c.lettera}</p>
      <p class="numero-grande">numero ${c.numero}</p>
      <p class="spiegazione">${descrivi(c)}</p>
    `;
  }

  celle.forEach(c => {
    c.el.addEventListener("click", () => seleziona(c));
    c.el.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        seleziona(c);
      }
    });
  });

  window.addEventListener("keydown", e => {
    const lettera = e.key.toUpperCase();
    if (mappaCelle[lettera]) seleziona(mappaCelle[lettera]);
  });
})();
