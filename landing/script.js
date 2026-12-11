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

  // Hero browser-frame interactive sample switcher (verified outputs from analyzer.py)
  const samples = {
    fake: {
      input:
        "Urgent Hiring! Work from home Data Entry Internship. Earn ₹3,500 daily with no experience needed. Contact HR on WhatsApp +91-9876543210 or email hr.hiring2026@gmail.com. Refundable registration fee of ₹499 required for ID creation.",
      riskScore: "99.0%",
      riskLevel: "HIGH RISK",
      mlConf: "99.8%",
      isDanger: true,
      alerts: [
        {
          title: "Upfront Payment / Fee Request",
          detail: "Found keywords: registration fee",
          danger: true,
        },
        {
          title: "Unverified Messaging App Recruitment",
          detail: "Found keywords: whatsapp",
          danger: true,
        },
        {
          title: "Unrealistic Salary / Easy Money Claims",
          detail: "Found keywords: no experience needed",
          danger: true,
        },
        {
          title: "Free / Non-Corporate Recruiter Email",
          detail: "Found keywords: @gmail.com",
          danger: true,
        },
      ],
      keywords: ["earn", "daily", "entry", "whatsapp", "needed", "email"],
    },
    genuine: {
      input:
        "Biomedical & Software Engineering Intern at Zoho Corporation, Chennai. Requirements: Strong proficiency in C, C++, or Python, problem-solving, and data structures. 6-month onsite internship with a monthly stipend of ₹25,000. Apply via our official careers portal.",
      riskScore: "1.0%",
      riskLevel: "LOW RISK",
      mlConf: "1.3%",
      isDanger: false,
      alerts: [
        {
          title: "No direct scam red flags detected in the text.",
          detail: "Official portal application flow & clear technical scope verified.",
          danger: false,
        },
      ],
      keywords: ["apply", "engineering", "requirements"],
    },
  };

  const sampleTabs = document.querySelectorAll(".sample-tab");
  const inputBox = document.getElementById("preview-input-text");
  const riskScoreEl = document.getElementById("preview-risk-score");
  const riskLevelEl = document.getElementById("preview-risk-level");
  const mlConfEl = document.getElementById("preview-ml-conf");
  const alertsEl = document.getElementById("preview-alerts");
  const keywordsEl = document.getElementById("preview-keywords");

  sampleTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const key = tab.getAttribute("data-sample");
      const data = key ? samples[key] : null;
      if (!data) return;

      sampleTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle("is-active", active);
        t.setAttribute("aria-selected", String(active));
      });

      if (inputBox) inputBox.textContent = data.input;
      if (riskScoreEl) {
        riskScoreEl.textContent = data.riskScore;
        riskScoreEl.classList.toggle("is-danger", data.isDanger);
        riskScoreEl.classList.toggle("is-safe", !data.isDanger);
      }
      if (riskLevelEl) {
        riskLevelEl.textContent = data.riskLevel;
        riskLevelEl.classList.toggle("is-danger", data.isDanger);
        riskLevelEl.classList.toggle("is-safe", !data.isDanger);
      }
      if (mlConfEl) mlConfEl.textContent = data.mlConf;

      if (alertsEl) {
        alertsEl.replaceChildren(
          ...data.alerts.map((item) => {
            const strip = document.createElement("div");
            strip.className = `alert-strip ${item.danger ? "is-danger" : "is-safe"}`;
            const strong = document.createElement("strong");
            strong.textContent = item.title;
            const span = document.createElement("span");
            span.textContent = item.detail;
            strip.append(strong, span);
            return strip;
          })
        );
      }

      if (keywordsEl) {
        keywordsEl.replaceChildren(
          ...data.keywords.map((word) => {
            const chip = document.createElement("span");
            chip.textContent = word;
            return chip;
          })
        );
      }
    });
  });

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
