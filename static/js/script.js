/* =========================================================
   AI Portfolio Maker — Frontend Logic
   ========================================================= */

(function () {
  "use strict";

  const TEMPLATES = window.__TEMPLATES__ || [];

  // ---------------------------------------------------------
  // STATE
  // ---------------------------------------------------------
  const state = {
    selectedTemplate: TEMPLATES.length ? TEMPLATES[0].id : "template1",
    resumeText: "",
    hasGeneratedOnce: false,
  };

  // ---------------------------------------------------------
  // ELEMENT REFERENCES
  // ---------------------------------------------------------
  const el = {
    templatesGrid: document.getElementById("templatesGrid"),
    selectedTemplateLabel: document.getElementById("selectedTemplateLabel"),

    tabBtns: document.querySelectorAll(".tab-btn"),
    tabPanels: document.querySelectorAll(".tab-panel"),

    dropzone: document.getElementById("dropzone"),
    fileInput: document.getElementById("fileInput"),
    fileStatus: document.getElementById("fileStatus"),
    fileName: document.getElementById("fileName"),
    clearFileBtn: document.getElementById("clearFileBtn"),

    resumeTextarea: document.getElementById("resumeTextarea"),
    charCount: document.getElementById("charCount"),
    clearTextBtn: document.getElementById("clearTextBtn"),

    formError: document.getElementById("formError"),
    generateBtn: document.getElementById("generateBtn"),

    loadingCard: document.getElementById("loadingCard"),
    loadingSteps: document.querySelectorAll("#loadingSteps li"),

    resultCard: document.getElementById("resultCard"),
    previewFrame: document.getElementById("previewFrame"),
    fullscreenBtn: document.getElementById("fullscreenBtn"),
    downloadBtn: document.getElementById("downloadBtn"),
    changeTemplateBtn: document.getElementById("changeTemplateBtn"),
    generateAgainBtn: document.getElementById("generateAgainBtn"),
  };

  // ---------------------------------------------------------
  // TEMPLATE GALLERY
  // ---------------------------------------------------------
  function renderTemplateCards() {
    el.templatesGrid.innerHTML = TEMPLATES.map((t) => `
      <div class="template-card ${t.id === state.selectedTemplate ? "selected" : ""}" data-template="${t.id}" tabindex="0" role="button" aria-pressed="${t.id === state.selectedTemplate}">
        <div class="template-preview" style="background:linear-gradient(135deg, ${t.accent}22, ${t.accent}55);">
          <div class="mini-bar" style="background:${t.accent};"></div>
          <div class="mini-line" style="width:40%; top:34px; left:14px; background:${t.accent};"></div>
          <div class="mini-line" style="width:60%; top:46px; left:14px; background:${t.accent}aa;"></div>
          <div class="mini-line" style="width:30%; top:58px; left:14px; background:${t.accent}88;"></div>
        </div>
        <div class="template-body">
          <h3>${t.name}</h3>
          <p>${t.description}</p>
          <button type="button" class="template-select-btn ${t.id === state.selectedTemplate ? "selected" : ""}">
            ${t.id === state.selectedTemplate ? "✓ Selected" : "Select"}
          </button>
        </div>
      </div>
    `).join("");

    el.templatesGrid.querySelectorAll(".template-card").forEach((card) => {
      card.addEventListener("click", () => selectTemplate(card.dataset.template));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          selectTemplate(card.dataset.template);
        }
      });
    });
  }

  function selectTemplate(templateId) {
    const wasSelected = state.selectedTemplate;
    state.selectedTemplate = templateId;
    const t = TEMPLATES.find((x) => x.id === templateId);
    el.selectedTemplateLabel.textContent = t ? t.name : templateId;
    renderTemplateCards();

    // If a portfolio was already generated, re-render it live with the new template
    if (state.hasGeneratedOnce && templateId !== wasSelected) {
      switchTemplateOnServer();
    } else {
      document.getElementById("create").scrollIntoView({ behavior: "smooth" });
    }
  }

  // ---------------------------------------------------------
  // TABS (Upload / Paste)
  // ---------------------------------------------------------
  el.tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      el.tabBtns.forEach((b) => b.classList.remove("active"));
      el.tabPanels.forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    });
  });

  // ---------------------------------------------------------
  // FILE UPLOAD (drag & drop + browse)
  // ---------------------------------------------------------
  el.dropzone.addEventListener("click", (e) => {
    // Avoid double-trigger when clicking the inner "Browse File" span
    if (e.target.tagName !== "INPUT") el.fileInput.click();
  });
  el.dropzone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.fileInput.click(); }
  });

  ["dragenter", "dragover"].forEach((evt) =>
    el.dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      el.dropzone.classList.add("dragover");
    })
  );
  ["dragleave", "drop"].forEach((evt) =>
    el.dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      el.dropzone.classList.remove("dragover");
    })
  );
  el.dropzone.addEventListener("drop", (e) => {
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  });

  el.fileInput.addEventListener("change", () => {
    const file = el.fileInput.files[0];
    if (file) handleFile(file);
  });

  el.clearFileBtn.addEventListener("click", () => {
    el.fileInput.value = "";
    el.fileStatus.hidden = true;
    state.resumeText = "";
  });

  async function handleFile(file) {
    hideError();
    if (!file.name.toLowerCase().endsWith(".txt")) {
      showError("Please upload a .txt file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("/api/upload", { method: "POST", body: formData });
      const data = await res.json();

      if (!data.success) {
        showError(data.error || "Could not upload the file.");
        return;
      }

      state.resumeText = data.text;
      el.fileName.textContent = `${data.filename} · ${data.text.length} characters`;
      el.fileStatus.hidden = false;
    } catch (err) {
      showError("Upload failed. Please check your connection and try again.");
    }
  }

  // ---------------------------------------------------------
  // PASTE TEXTAREA
  // ---------------------------------------------------------
  el.resumeTextarea.addEventListener("input", () => {
    const len = el.resumeTextarea.value.length;
    el.charCount.textContent = `${len} character${len === 1 ? "" : "s"}`;
  });

  el.clearTextBtn.addEventListener("click", () => {
    el.resumeTextarea.value = "";
    el.charCount.textContent = "0 characters";
  });

  // ---------------------------------------------------------
  // GENERATE PORTFOLIO
  // ---------------------------------------------------------
  el.generateBtn.addEventListener("click", () => {
    const activeTab = document.querySelector(".tab-btn.active").dataset.tab;
    const resumeText = activeTab === "upload" ? state.resumeText : el.resumeTextarea.value.trim();

    hideError();

    if (!resumeText) {
      showError("Please upload a resume file or paste your resume text before generating.");
      return;
    }

    generatePortfolio(resumeText, false);
  });

  el.generateAgainBtn.addEventListener("click", () => {
    el.resultCard.hidden = true;
    el.formError.hidden = true;
    document.getElementById("create").scrollIntoView({ behavior: "smooth" });
  });

  el.changeTemplateBtn.addEventListener("click", () => {
    document.getElementById("templates").scrollIntoView({ behavior: "smooth" });
  });

  async function generatePortfolio(resumeText, useCache) {
    el.generateBtn.disabled = true;
    el.resultCard.hidden = true;
    el.loadingCard.hidden = false;
    animateLoadingSteps();

    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          resume_text: resumeText,
          template: state.selectedTemplate,
          use_cache: useCache,
        }),
      });
      const data = await res.json();

      // small delay so the loading animation feels natural, not jumpy
      await wait(600);

      if (!data.success) {
        el.loadingCard.hidden = true;
        showError(data.error || "Something went wrong while generating your portfolio.");
        return;
      }

      state.hasGeneratedOnce = true;
      state.resumeText = resumeText;
      showResult(data.portfolio_url, data.download_url);
    } catch (err) {
      el.loadingCard.hidden = true;
      showError("Could not reach the server. Please make sure the app is running.");
    } finally {
      el.generateBtn.disabled = false;
    }
  }

  async function switchTemplateOnServer() {
    try {
      const res = await fetch("/api/switch-template", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ template: state.selectedTemplate }),
      });
      const data = await res.json();
      if (data.success) {
        showResult(data.portfolio_url, data.download_url);
        document.getElementById("create").scrollIntoView({ behavior: "smooth" });
      } else {
        showError(data.error || "Could not switch template.");
      }
    } catch (err) {
      showError("Could not reach the server while switching templates.");
    }
  }

  function showResult(previewUrl, downloadUrl) {
    el.loadingCard.hidden = true;
    const cacheBust = `?t=${Date.now()}`;
    el.previewFrame.src = previewUrl + cacheBust;
    el.fullscreenBtn.href = previewUrl + cacheBust;
    el.downloadBtn.href = downloadUrl;
    el.resultCard.hidden = false;
    el.resultCard.scrollIntoView({ behavior: "smooth" });
  }

  function animateLoadingSteps() {
    el.loadingSteps.forEach((li) => li.classList.remove("active", "done"));
    let i = 0;
    const total = el.loadingSteps.length;

    function next() {
      if (i > 0) el.loadingSteps[i - 1].classList.add("done");
      if (i < total) {
        el.loadingSteps[i].classList.add("active");
        i++;
        setTimeout(next, 550);
      }
    }
    next();
  }

  function showError(message) {
    el.formError.textContent = message;
    el.formError.hidden = false;
  }
  function hideError() {
    el.formError.hidden = true;
  }
  function wait(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  // ---------------------------------------------------------
  // INIT
  // ---------------------------------------------------------
  renderTemplateCards();
  if (TEMPLATES.length) {
    el.selectedTemplateLabel.textContent = TEMPLATES[0].name;
  }
})();
