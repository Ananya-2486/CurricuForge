function showError(message) {
  const errorBox = document.getElementById("errorBox");
  if (!errorBox) return;
  errorBox.textContent = message;
  errorBox.style.display = "block";
}

function clearError() {
  const errorBox = document.getElementById("errorBox");
  if (!errorBox) return;
  errorBox.textContent = "";
  errorBox.style.display = "none";
}

function setStatus(message) {
  const status = document.getElementById("generationStatus");
  if (!status) return;
  status.textContent = message;
}

function setFormDisabled(disabled) {
  const controls = document.querySelectorAll("#skill, #level, #semesters, #hours, #industry");
  if (!controls.length) return;
  controls.forEach((control) => {
    control.disabled = disabled;
  });
}

function setDownloadState(enabled, filename = "") {
  const link = document.getElementById("downloadLink");
  const button = document.getElementById("downloadBtn");

  if (!link || !button) return;

  if (enabled && filename) {
    link.href = `/download/${filename}`;
    link.setAttribute("aria-disabled", "false");
    button.disabled = false;
    button.title = "Download generated curriculum PDF";
  } else {
    link.removeAttribute("href");
    link.setAttribute("aria-disabled", "true");
    button.disabled = true;
    button.title = "Generate curriculum first";
  }
}

function validatePayload(payload) {
  const levels = ["Diploma", "BTech", "Masters", "Certification"];
  if (!payload.skill.trim()) return "Skill/domain is required.";
  if (!levels.includes(payload.level)) return "Please select a valid education level.";

  const sem = Number(payload.semesters);
  if (!Number.isInteger(sem) || sem < 1 || sem > 12) return "Semesters must be an integer between 1 and 12.";

  const hourPattern = /^\d+(\s*[-–—]\s*\d+)?$/;
  if (!hourPattern.test(payload.hours.trim())) return "Weekly hours must be like 20 or 20-25.";

  if (!payload.industry.trim()) return "Industry focus is required.";
  return "";
}

function readPayload() {
  if (!document.getElementById("skill")) {
    return { skill: "", level: "", semesters: "", hours: "", industry: "" };
  }
  return {
    skill: document.getElementById("skill").value,
    level: document.getElementById("level").value,
    semesters: document.getElementById("semesters").value,
    hours: document.getElementById("hours").value,
    industry: document.getElementById("industry").value,
  };
}

function syncGenerateButtonState(showInlineFeedback = false) {
  const btn = document.getElementById("generateBtn");
  if (!btn) return { payload: readPayload(), validationError: "" };
  const payload = readPayload();
  const validationError = validatePayload(payload);
  btn.disabled = Boolean(validationError);

  if (showInlineFeedback && validationError) {
    showError(validationError);
  } else if (!validationError) {
    clearError();
  }

  return { payload, validationError };
}

function createSemesterAccordion(semesterData, isOpen) {
  const item = document.createElement("article");
  item.className = "accordion-item";
  if (isOpen) item.classList.add("open");

  const toggle = document.createElement("button");
  toggle.className = "accordion-btn";
  toggle.type = "button";
  toggle.textContent = `Semester ${semesterData.semester}`;
  toggle.addEventListener("click", () => {
    item.classList.toggle("open");
  });

  const content = document.createElement("div");
  content.className = "accordion-content";

  const card = document.createElement("div");
  card.className = "course-card";

  const title = document.createElement("h3");
  title.textContent = semesterData.course_name;

  const meta = document.createElement("p");
  meta.className = "course-meta";
  meta.innerHTML = `Credits: ${semesterData.credits}<br>Weekly Contact Hours: ${semesterData.weekly_hours}<br>Assessment: Continuous + Project-based`;

  const topicsHeading = document.createElement("h4");
  topicsHeading.textContent = "Topics";
  const topicsWrap = document.createElement("div");
  topicsWrap.className = "topics";
  semesterData.topics.forEach((topic) => {
    const pill = document.createElement("span");
    pill.className = "topic-pill";
    pill.textContent = topic;
    topicsWrap.appendChild(pill);
  });

  const outcomesHeading = document.createElement("h4");
  outcomesHeading.textContent = "Learning Outcomes";
  const outcomesList = document.createElement("ul");
  outcomesList.className = "outcomes";
  semesterData.learning_outcomes.forEach((outcome) => {
    const li = document.createElement("li");
    li.textContent = outcome;
    outcomesList.appendChild(li);
  });

  card.appendChild(title);
  card.appendChild(meta);
  card.appendChild(topicsHeading);
  card.appendChild(topicsWrap);
  card.appendChild(outcomesHeading);
  card.appendChild(outcomesList);
  content.appendChild(card);

  item.appendChild(toggle);
  item.appendChild(content);
  return item;
}

function renderOutput(structured) {
  const output = document.getElementById("output");
  output.innerHTML = "";

  const semesters = Array.isArray(structured?.semesters) ? structured.semesters : [];
  semesters.forEach((semesterData, index) => {
    output.appendChild(createSemesterAccordion(semesterData, index === 0));
  });

  const capstone = structured?.capstone;
  if (capstone) {
    const capstoneCard = document.createElement("article");
    capstoneCard.className = "capstone-card";

    const title = document.createElement("h3");
    title.className = "capstone-title";
    title.textContent = `Capstone: ${capstone.title || "Project"}`;

    const description = document.createElement("p");
    description.textContent = capstone.description || "";

    const list = document.createElement("ul");
    list.className = "outcomes";
    (capstone.deliverables || []).forEach((item) => {
      const li = document.createElement("li");
      li.textContent = item;
      list.appendChild(li);
    });

    capstoneCard.appendChild(title);
    capstoneCard.appendChild(description);
    capstoneCard.appendChild(list);
    output.appendChild(capstoneCard);
  }
}

async function generateCurriculum() {
  const btn = document.getElementById("generateBtn");
  const loading = document.getElementById("loadingText");

  if (!btn || !loading) return;

  clearError();
  setDownloadState(false);

  const { payload, validationError } = syncGenerateButtonState(true);
  if (validationError) {
    setStatus("Please fix input fields and try again.");
    return;
  }

  setFormDisabled(true);
  btn.disabled = true;
  btn.innerText = "Generating curriculum...";
  loading.style.display = "flex";
  setStatus("Generating curriculum using AI...");

  try {
    const res = await fetch("/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();
    if (!res.ok || !data.success) {
      throw new Error(data.error || "Generation failed. Please try again.");
    }

    renderOutput(data.structured);
    setDownloadState(true, data.pdf);
    const generatedCount = Array.isArray(data?.structured?.semesters) ? data.structured.semesters.length : 0;
    setStatus(`✅ Curriculum ready: ${generatedCount} semesters generated`);
    if (data.warning) {
      showError(data.warning);
    }
    const output = document.getElementById("output");
    if (output) {
      output.scrollIntoView({ behavior: "smooth" });
    }
  } catch (err) {
    showError(err.message || "Generation failed. Please try again.");
    setStatus("Generation failed. Verify Ollama and try again.");
  } finally {
    setFormDisabled(false);
    btn.disabled = false;
    btn.innerText = "Generate Curriculum";
    loading.style.display = "none";
    syncGenerateButtonState(false);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const controls = document.querySelectorAll("#skill, #level, #semesters, #hours, #industry");
  controls.forEach((control) => {
    control.addEventListener("input", () => syncGenerateButtonState(false));
    control.addEventListener("change", () => syncGenerateButtonState(false));
  });

  syncGenerateButtonState(false);
  setDownloadState(false);

  const contactForm = document.getElementById("contactForm");
  if (contactForm) {
    contactForm.addEventListener("submit", (event) => {
      event.preventDefault();
      alert("Thank you! We'll get back to you soon.");
      contactForm.reset();
    });
  }
});
