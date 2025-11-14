// ================================
// PG Strategy – Mailing Manager DEMO
// Versão Simplificada: 1 LISTA DE FILTROS
// ================================
document.addEventListener("DOMContentLoaded", () => {
  const API_BASE = "/api";
  const $ = (id) => document.getElementById(id);

  // =========================
  // Navegação
  // =========================
  document.querySelectorAll(".dropdown .nav-btn").forEach((b) =>
    b.addEventListener("click", () => b.parentElement.classList.toggle("active"))
  );

  document.querySelectorAll(".tab-link").forEach((btn) => {
    btn.addEventListener("click", () => {
      const id = "tab-" + btn.dataset.tab;
      document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
      $(id)?.classList.add("active");
    });
  });

  document.querySelectorAll(".go-adm").forEach((btn) =>
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
      $("tab-adm")?.classList.add("active");
    })
  );

  // =========================
  // DRAG & DROP (unificado)
  // =========================
  function enableDragList(ul) {
    let dragged = null;

    ul.addEventListener("dragstart", (e) => {
      if (e.target.tagName !== "LI") return;
      dragged = e.target;
      dragged.classList.add("dragging");
      e.dataTransfer.effectAllowed = "move";
    });

    ul.addEventListener("dragend", () => {
      if (dragged) dragged.classList.remove("dragging");
      dragged = null;
    });

    ul.addEventListener("dragover", (e) => {
      e.preventDefault();
      if (!dragged) return;

      const after = getAfter(ul, e.clientY);
      if (!after) ul.appendChild(dragged);
      else ul.insertBefore(dragged, after);
    });
  }

  function getAfter(ul, y) {
    const els = [...ul.querySelectorAll("li:not(.dragging)")];

    return els.reduce(
      (closest, child) => {
        const box = child.getBoundingClientRect();
        const offset = y - (box.top + box.height / 2);

        if (offset < 0 && offset > closest.offset) {
          return { offset, element: child };
        }
        return closest;
      },
      { offset: -Infinity, element: null }
    ).element;
  }

  function setList(ul, arr) {
    ul.innerHTML = "";
    arr.forEach((v) => {
      const li = document.createElement("li");
      li.textContent = v;
      li.draggable = true;
      ul.appendChild(li);
    });
    enableDragList(ul);
  }

  function getList(ul) {
    return [...ul.querySelectorAll("li")].map((x) => x.textContent.trim());
  }

  // =========================
  // ELEMENTOS
  // =========================
  const carteiraSelect = $("carteiraSelect");
  const filtrosDisponiveis = $("filtrosDisponiveis"); // única lista arrastável
  const phoneOrder = $("phoneOrder");

  const previewTable = $("previewTable");

  const btnPreview = $("btnPreview");
  const btnExport = $("btnExport");
  const btnListarMailingsAnalista = $("btnListarMailingsAnalista");

  const analistaEmpty = $("analistaEmpty");
  const analistaContent = $("analistaContent");

  const exTableAnalistaBody = $("exTableAnalista")?.querySelector("tbody");

  // =========================
  // Painel
  // =========================
  function enableAnalista(ok) {
    [btnPreview, btnExport, btnListarMailingsAnalista].forEach((b) => (b.disabled = !ok));
    if (ok) {
      analistaEmpty.classList.add("hidden");
      analistaContent.classList.remove("hidden");
    } else {
      analistaEmpty.classList.remove("hidden");
      analistaContent.classList.add("hidden");
    }
  }

  // =========================
  // LOAD CARTEIRAS
  // =========================
  async function loadCarteiras() {
    const r = await fetch(`${API_BASE}/carteiras`);
    const data = await r.json();

    carteiraSelect.innerHTML = "";
    data.forEach((c) => carteiraSelect.appendChild(new Option(c.nome, c.nome)));

    if (data.length === 0) {
      enableAnalista(false);
      return;
    }

    enableAnalista(true);
    await loadFiltrosAnalista(data[0].nome);
    await loadPhoneRanking();
  }

  // =========================
  // LOAD FILTROS (apenas uma lista)
  // =========================
  async function loadFiltrosAnalista(carteira) {
    const r = await fetch(`${API_BASE}/${carteira}/filtros`);
    const data = await r.json();
    setList(filtrosDisponiveis, data.map((f) => f.id));
  }

  // =========================
  // LOAD PHONE RANKING
  // =========================
  async function loadPhoneRanking() {
    const r = await fetch(`${API_BASE}/admin/phone-ranking`);
    const data = await r.json();
    setList(phoneOrder, data.campos);
  }

  // =========================
  // PREVIEW
  // =========================
  async function gerarPreview() {
    const req = {
      carteira: carteiraSelect.value,
      filtros_ordenados: getList(filtrosDisponiveis),
      ordem_telefones: getList(phoneOrder),
    };

    const r = await fetch(`${API_BASE}/mailing/preview`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
    });

    const data = await r.json();
    const rows = data.linhas || [];

    if (!rows.length) {
      previewTable.innerHTML = "<thead></thead><tbody><tr><td>Sem dados</td></tr></tbody>";
      return;
    }

    const cols = Object.keys(rows[0]);

    previewTable.innerHTML = `
      <thead><tr>${cols.map((c) => `<th>${c}</th>`).join("")}</tr></thead>
      <tbody>
        ${rows
          .map((l) => `<tr>${cols.map((c) => `<td>${l[c] ?? ""}</td>`).join("")}</tr>`)
          .join("")}
      </tbody>
    `;
  }

  // =========================
  // EXPORT
  // =========================
  async function exportarCsv() {
    const req = {
      carteira: carteiraSelect.value,
      filtros_ordenados: getList(filtrosDisponiveis),
      ordem_telefones: getList(phoneOrder),
    };

    const r = await fetch(`${API_BASE}/mailing/export`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
    });

    const blob = await r.blob();
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = `mailing_${req.carteira}.csv`;
    a.click();

    URL.revokeObjectURL(url);
  }

  // =========================
  // LISTAR SALVOS
  // =========================
  async function listarMailingsAnalista() {
    const carteira = carteiraSelect.value;
    const r = await fetch(`${API_BASE}/mailing/list/${carteira}`);
    const data = await r.json();

    exTableAnalistaBody.innerHTML = data.files
      .map(
        (f) => `
        <tr>
          <td>${f.date}</td>
          <td>${f.total}</td>
          <td>${
            f.reprocessable
              ? `<button class="pg-btn" data-date="${f.date}">Reprocessar</button>`
              : `<span class="muted">Sem JSON</span>`
          }</td>
        </tr>`
      )
      .join("");

    exTableAnalistaBody.querySelectorAll("button.pg-btn").forEach((btn) =>
      btn.addEventListener("click", async () => {
        const date = btn.dataset.date;
        const res = await fetch(`${API_BASE}/mailing/reprocess?carteira=${carteira}&date=${date}`);
        const blob = await res.blob();

        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `mailing_${carteira}_${date}_reprocessado.csv`;
        a.click();
        URL.revokeObjectURL(url);
      })
    );
  }

  // =========================
  // Eventos
  // =========================
  btnPreview.addEventListener("click", gerarPreview);
  btnExport.addEventListener("click", exportarCsv);
  btnListarMailingsAnalista.addEventListener("click", listarMailingsAnalista);

  carteiraSelect.addEventListener("change", async () => {
    await loadFiltrosAnalista(carteiraSelect.value);
    previewTable.innerHTML = "";
    exTableAnalistaBody.innerHTML = "";
  });

  // =========================
  // INIT
  // =========================
  (async () => {
    await loadCarteiras();
  })();
});
