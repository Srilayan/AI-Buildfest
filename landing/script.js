(function () {
  // Mobile navigation toggle
  const navToggle = document.querySelector(".nav-toggle");
  const primaryNav = document.getElementById("primary-nav");

  if (navToggle && primaryNav) {
    navToggle.addEventListener("click", () => {
      const expanded = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!expanded));
      primaryNav.classList.toggle("is-open", !expanded);
    });

    primaryNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navToggle.setAttribute("aria-expanded", "false");
        primaryNav.classList.remove("is-open");
      });
    });
  }

  // Copy command buttons
  document.querySelectorAll(".copy-btn").forEach((button) => {
    button.addEventListener("click", async () => {
      const targetId = button.getAttribute("data-copy-target");
      const targetEl = targetId ? document.getElementById(targetId) : null;
      const labelEl = button.querySelector(".copy-label");
      if (!targetEl || !labelEl) return;

      const commandText = targetEl.textContent.replace(/\s+/g, " ").trim();
      try {
        await navigator.clipboard.writeText(commandText);
        labelEl.textContent = "Copied";
      } catch {
        labelEl.textContent = "Ready";
      }
      setTimeout(() => {
        labelEl.textContent = "Copy";
      }, 1800);
    });
  });

  // Sample postings
  const sampleTexts = {
    fake:
      "Urgent Hiring! Work from home Data Entry Internship. Earn ₹3,500 daily with no experience needed. Contact HR on WhatsApp +91-9876543210 or email hr.hiring2026@gmail.com. Refundable registration fee of ₹499 required for ID creation.",
    genuine:
      "Biomedical & Software Engineering Intern at Zoho Corporation, Chennai. Requirements: Strong proficiency in C, C++, or Python, problem-solving, and data structures. 6-month onsite internship with a monthly stipend of ₹25,000. Apply via our official careers portal.",
  };

  // Exact RED_FLAG_PATTERNS from analyzer.py for offline/static fallback
  const RED_FLAG_PATTERNS = [
    [
      "Upfront Payment / Fee Request",
      /(?:registration|training|kit|training kit|joining|onboarding|application|verification|id card|processing|security|refundable)\s+(?:fees|fee|charges|charge|deposit)|(?:pay|deposit|send|transfer)\s+(?:rs\.?|inr|₹)\s*\d+|(?:fees|fee|charges|charge|deposit)\s+(?:of\s+)?(?:rs\.?|inr|₹)\s*\d+|pay\s+(?:rs\.?|₹)/gi,
    ],
    [
      "Unverified Messaging App Recruitment",
      /(whatsapp|telegram|dm us|message on insta|wa\.me|t\.me)/gi,
    ],
    [
      "Unrealistic Salary / Easy Money Claims",
      /(earn daily|earn per day|no experience needed|guaranteed job|100% placement|part time earn|instant payout)/gi,
    ],
    [
      "Sensitive Personal Document Request",
      /(aadhar|aadhaar|pan card|bank account details|otp|upi pin)/gi,
    ],
    [
      "Free / Non-Corporate Recruiter Email",
      /(@gmail\.com|@yahoo\.com|@hotmail\.com|@outlook\.com)/gi,
    ],
  ];

  const SUSPICIOUS_TERMS = {
    earn: 2.1,
    daily: 1.9,
    whatsapp: 2.0,
    telegram: 2.0,
    registration: 2.2,
    deposit: 1.9,
    fee: 1.8,
    charges: 1.6,
    refundable: 1.7,
    aadhar: 2.1,
    aadhaar: 2.1,
    payout: 1.7,
    guaranteed: 1.6,
    typing: 1.4,
  };

  function analyzeInBrowser(text) {
    const lower = text.toLowerCase();
    const triggeredFlags = [];
    for (const [label, regex] of RED_FLAG_PATTERNS) {
      const rawMatches = lower.match(regex);
      if (rawMatches && rawMatches.length > 0) {
        triggeredFlags.push([label, Array.from(new Set(rawMatches))]);
      }
    }

    const words = Array.from(new Set(lower.match(/\b[a-z]{3,}\b/g) || []));
    const matchedTerms = words
      .filter((w) => w in SUSPICIOUS_TERMS)
      .sort((a, b) => SUSPICIOUS_TERMS[b] - SUSPICIOUS_TERMS[a])
      .slice(0, 6);

    const termScore = matchedTerms.reduce((acc, w) => acc + SUSPICIOUS_TERMS[w], 0);
    const mlProb = Math.min(0.998, 1 / (1 + Math.exp(-(termScore - 2.4))));

    const flagWeights = {
      "Upfront Payment / Fee Request": 0.25,
      "Sensitive Personal Document Request": 0.25,
      "Unrealistic Salary / Easy Money Claims": 0.18,
      "Unverified Messaging App Recruitment": 0.15,
    };
    const otherFlagCount = triggeredFlags.filter(
      ([label]) => label !== "Free / Non-Corporate Recruiter Email"
    ).length;

    let ruleBoost = 0;
    for (const [label] of triggeredFlags) {
      if (label === "Free / Non-Corporate Recruiter Email") {
        ruleBoost += otherFlagCount > 0 ? 0.12 : 0.04;
      } else {
        ruleBoost += flagWeights[label] || 0.15;
      }
    }
    ruleBoost = Math.min(ruleBoost, 0.55);

    let finalRisk = Math.min(mlProb * 0.75 + ruleBoost, 0.99);

    if (
      triggeredFlags.some(
        ([label]) =>
          label === "Upfront Payment / Fee Request" ||
          label === "Sensitive Personal Document Request"
      )
    ) {
      finalRisk = Math.max(finalRisk, 0.45);
    }

    let riskLevel = "LOW RISK";
    if (finalRisk >= 0.65) riskLevel = "HIGH RISK";
    else if (finalRisk >= 0.35) riskLevel = "MEDIUM RISK";

    return {
      risk_score: Number((finalRisk * 100).toFixed(1)),
      ml_confidence: Number((mlProb * 100).toFixed(1)),
      risk_level: riskLevel,
      triggered_flags: triggeredFlags,
      ml_keywords: riskLevel === "LOW RISK" ? [] : matchedTerms,
      engine: "browser-fallback",
    };
  }

  const formEl = document.getElementById("analyzer-form");
  const textareaEl = document.getElementById("preview-input-text");
  const fileInputEl = document.getElementById("posting-file-input");
  const dropZoneEl = document.getElementById("drop-zone");
  const uploadStatusEl = document.getElementById("upload-status-text");
  const clearBtnEl = document.getElementById("clear-input-btn");
  const submitBtnEl = document.getElementById("analyze-submit-btn");
  const feedbackEl = document.getElementById("preview-feedback");
  const statusBadgeEl = document.getElementById("preview-status-badge");
  const sampleTabs = document.querySelectorAll(".sample-tab");
  const riskScoreEl = document.getElementById("preview-risk-score");
  const riskLevelEl = document.getElementById("preview-risk-level");
  const mlConfEl = document.getElementById("preview-ml-conf");
  const alertsEl = document.getElementById("preview-alerts");
  const keywordsEl = document.getElementById("preview-keywords");
  const keywordsLabelEl = document.getElementById("preview-keywords-label");

  // Focus detector input when jumping via #detector links
  document.querySelectorAll('a[href="#detector"]').forEach((link) => {
    link.addEventListener("click", () => {
      if (textareaEl) {
        setTimeout(() => textareaEl.focus({ preventScroll: true }), 250);
      }
    });
  });

  function resetResults() {
    if (riskScoreEl) {
      riskScoreEl.textContent = "—";
      riskScoreEl.classList.remove("is-danger", "is-warn", "is-safe");
    }
    if (riskLevelEl) {
      riskLevelEl.textContent = "AWAITING INPUT";
      riskLevelEl.classList.remove("is-danger", "is-warn", "is-safe");
      riskLevelEl.classList.add("is-idle");
    }
    if (mlConfEl) {
      mlConfEl.textContent = "—";
    }
    if (alertsEl) {
      const strip = document.createElement("div");
      strip.className = "alert-strip is-idle";
      const strong = document.createElement("strong");
      strong.textContent = "No posting analyzed yet.";
      const span = document.createElement("span");
      span.textContent =
        "Paste a job or internship description or upload a text file, then click Analyze Posting.";
      strip.append(strong, span);
      alertsEl.replaceChildren(strip);
    }
    if (keywordsLabelEl) {
      keywordsLabelEl.textContent = "Model Keyword Check";
    }
    if (keywordsEl) {
      const chip = document.createElement("span");
      chip.textContent = "awaiting scan";
      keywordsEl.replaceChildren(chip);
    }
  }

  function setFeedback(message) {
    if (!feedbackEl) return;
    if (!message) {
      feedbackEl.hidden = true;
      feedbackEl.textContent = "";
      return;
    }
    feedbackEl.textContent = message;
    feedbackEl.hidden = false;
  }

  function renderResult(result) {
    const toneClass =
      result.risk_level === "HIGH RISK"
        ? "is-danger"
        : result.risk_level === "MEDIUM RISK"
          ? "is-warn"
          : "is-safe";

    if (riskScoreEl) {
      riskScoreEl.textContent = `${Number(result.risk_score).toFixed(1)}%`;
      riskScoreEl.classList.remove("is-danger", "is-warn", "is-safe");
      riskScoreEl.classList.add(toneClass);
    }

    if (riskLevelEl) {
      riskLevelEl.textContent = result.risk_level;
      riskLevelEl.classList.remove("is-danger", "is-warn", "is-safe", "is-idle");
      riskLevelEl.classList.add(toneClass);
    }

    if (mlConfEl) {
      mlConfEl.textContent = `${Number(result.ml_confidence).toFixed(1)}%`;
    }

    if (statusBadgeEl) {
      statusBadgeEl.textContent =
        result.engine === "python-ml"
          ? "Active Engine: Python ML (LinearSVC)"
          : "Active Engine: Browser Rule Engine";
    }

    if (alertsEl) {
      const flags = result.triggered_flags || [];
      if (flags.length > 0) {
        alertsEl.replaceChildren(
          ...flags.map(([label, matches]) => {
            const strip = document.createElement("div");
            strip.className = "alert-strip is-danger";
            const strong = document.createElement("strong");
            strong.textContent = label;
            const span = document.createElement("span");
            span.textContent = `Found keywords: ${(matches || []).join(", ")}`;
            strip.append(strong, span);
            return strip;
          })
        );
      } else {
        const strip = document.createElement("div");
        strip.className = "alert-strip is-safe";
        const strong = document.createElement("strong");
        strong.textContent = "No direct scam red flags detected in the text.";
        const span = document.createElement("span");
        span.textContent =
          result.risk_level === "LOW RISK"
            ? "No payment, personal document, or unverified messaging triggers matched."
            : "Review ML confidence and verify employer domain before applying.";
        strip.append(strong, span);
        alertsEl.replaceChildren(strip);
      }
    }

    if (keywordsEl) {
      const terms = result.ml_keywords || [];
      if (result.risk_level !== "LOW RISK" && terms.length > 0) {
        if (keywordsLabelEl) {
          keywordsLabelEl.textContent = "Suspicious Words Flagged by Trained Model";
        }
        keywordsEl.replaceChildren(
          ...terms.map((word) => {
            const chip = document.createElement("span");
            chip.textContent = word;
            return chip;
          })
        );
      } else {
        if (keywordsLabelEl) {
          keywordsLabelEl.textContent = "Model Keyword Check";
        }
        const emptyChip = document.createElement("span");
        emptyChip.textContent = "no suspicious keywords flagged";
        keywordsEl.replaceChildren(emptyChip);
      }
    }
  }

  async function runAnalysis(rawText) {
    const text = (rawText || "").trim();
    if (!text) {
      setFeedback("Please paste a job description or upload a text file before analyzing.");
      return;
    }
    setFeedback("");

    if (submitBtnEl) {
      submitBtnEl.disabled = true;
      submitBtnEl.textContent = "Analyzing...";
    }

    try {
      let result = null;
      if (window.location.protocol.startsWith("http")) {
        try {
          const response = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
          });
          if (response.ok) {
            result = await response.json();
          }
        } catch {
          // Backend not running on this origin; use browser fallback below
        }
      }

      if (!result) {
        result = analyzeInBrowser(text);
      }
      renderResult(result);
    } finally {
      if (submitBtnEl) {
        submitBtnEl.disabled = false;
        submitBtnEl.textContent = "Analyze Posting";
      }
    }
  }

  async function handleUploadedFile(file) {
    if (!file) return;
    const allowedExt = /\.(txt|md|csv|json|eml|log)$/i;
    const isTextMime = file.type.startsWith("text/") || file.type === "application/json";

    if (!isTextMime && !allowedExt.test(file.name)) {
      setFeedback(
        `Cannot read "${file.name}" directly in the browser. Please upload a .txt, .md, .csv, .eml, or .json file, or paste the job text above.`
      );
      return;
    }

    try {
      const content = await file.text();
      if (!content.trim()) {
        setFeedback(`"${file.name}" is empty. Please choose a file with job posting text.`);
        return;
      }
      if (textareaEl) {
        textareaEl.value = content.slice(0, 50000);
      }
      if (uploadStatusEl) {
        const sizeKb = (file.size / 1024).toFixed(1);
        uploadStatusEl.textContent = `Loaded: ${file.name} (${sizeKb} KB)`;
      }
      sampleTabs.forEach((t) => t.classList.remove("is-active"));
      await runAnalysis(content.slice(0, 50000));
    } catch {
      setFeedback(`Could not read "${file.name}". Please copy and paste its text instead.`);
    }
  }

  if (formEl && textareaEl) {
    formEl.addEventListener("submit", (event) => {
      event.preventDefault();
      runAnalysis(textareaEl.value);
    });
  }

  if (fileInputEl) {
    fileInputEl.addEventListener("change", () => {
      const file = fileInputEl.files && fileInputEl.files[0];
      if (file) handleUploadedFile(file);
      fileInputEl.value = "";
    });
  }

  if (dropZoneEl) {
    ["dragenter", "dragover"].forEach((evt) => {
      dropZoneEl.addEventListener(evt, (event) => {
        event.preventDefault();
        dropZoneEl.classList.add("is-dragover");
      });
    });

    ["dragleave", "drop"].forEach((evt) => {
      dropZoneEl.addEventListener(evt, (event) => {
        event.preventDefault();
        dropZoneEl.classList.remove("is-dragover");
      });
    });

    dropZoneEl.addEventListener("drop", (event) => {
      const file = event.dataTransfer && event.dataTransfer.files && event.dataTransfer.files[0];
      if (file) handleUploadedFile(file);
    });
  }

  if (clearBtnEl && textareaEl) {
    clearBtnEl.addEventListener("click", () => {
      textareaEl.value = "";
      if (uploadStatusEl) {
        uploadStatusEl.textContent = "Drag & drop or choose a text file";
      }
      sampleTabs.forEach((t) => t.classList.remove("is-active"));
      setFeedback("");
      resetResults();
      textareaEl.focus();
    });
  }

  sampleTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const key = tab.getAttribute("data-sample");
      const text = key ? sampleTexts[key] : null;
      if (!text || !textareaEl) return;

      sampleTabs.forEach((t) => t.classList.toggle("is-active", t === tab));
      textareaEl.value = text;
      if (uploadStatusEl) {
        uploadStatusEl.textContent = `Preset loaded: ${key === "fake" ? "Fake Sample" : "Genuine Sample"}`;
      }
      runAnalysis(text);
    });
  });

  // Check if Python ML backend is active on page load
  if (window.location.protocol.startsWith("http") && statusBadgeEl) {
    fetch("/api/health")
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data && data.status === "ok") {
          statusBadgeEl.textContent = "Active Engine: Python ML (LinearSVC)";
        }
      })
      .catch(() => {});
  }

  // Blog technical notes modal
  const notes = [
    {
      meta: "Featured Note · Architecture",
      title: "Why Calibrated LinearSVC + Regex Rules Catch WhatsApp Internship Scams",
      body: "GuardHire AI combines a TF-IDF vectorizer (15,000 unigrams and bigrams) with a class-balanced LinearSVC wrapped in CalibratedClassifierCV so output scores reflect true probabilities. Because global datasets under-represent Indian UPI/WhatsApp fee scams, analyzer.py blends ml_prob * 0.75 with a deterministic rule_boost of +0.15 per triggered red-flag category (capped at 0.45), reaching 99.0% risk on scam offers while keeping legitimate campus postings near 1.0%.",
    },
    {
      meta: "Dataset · Training",
      title: "Weighting Local Indian Scam Signals Alongside Kaggle Data",
      body: "train_model.py loads the 17,880-row fake_job_postings.csv dataset and concatenates 12 curated Indian fake and genuine internship examples repeated 15x. That weighting ensures terms such as registration fee, aadhar, telegram, and stipend-backed roles at Indian engineering employers carry calibrated SVM coefficients.",
    },
    {
      meta: "Deployment · Cloud",
      title: "Deploying Trained scikit-learn Pickles Safely on Streamlit Cloud",
      body: "Only fraud_model.pkl (~1.2 MB) and feature_weights.pkl (~512 KB) are needed at runtime; the 50 MB fake_job_postings.csv stays ignored in .gitignore. Pinning scikit-learn==1.10.0, joblib==1.6.0, pandas==3.1.2, and streamlit==1.68.0 in requirements.txt alongside Python 3.13 prevents pickle version mismatches on Streamlit Community Cloud.",
    },
  ];

  const modal = document.getElementById("note-modal");
  const modalMeta = document.getElementById("modal-meta");
  const modalTitle = document.getElementById("modal-title");
  const modalBody = document.getElementById("modal-body");
  let lastFocused = null;

  document.querySelectorAll(".read-note-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.getAttribute("data-post-id"));
      const note = notes[idx];
      if (!note || !modal) return;
      lastFocused = document.activeElement;
      if (modalMeta) modalMeta.textContent = note.meta;
      if (modalTitle) modalTitle.textContent = note.title;
      if (modalBody) modalBody.textContent = note.body;
      modal.hidden = false;
      const closeBtn = modal.querySelector(".modal-close");
      if (closeBtn) closeBtn.focus();
    });
  });

  function closeModal() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    if (lastFocused && typeof lastFocused.focus === "function") {
      lastFocused.focus();
    }
  }

  document.querySelectorAll("[data-close-modal='true']").forEach((el) => {
    el.addEventListener("click", closeModal);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeModal();
  });
})();
