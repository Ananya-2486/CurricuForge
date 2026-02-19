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

function startProgressiveStatus() {
  const stages = [
    { delay: 0, message: "Generating semester structure..." },
    { delay: 9000, message: "Generating topics..." },
    { delay: 22000, message: "Finalizing curriculum..." },
  ];

  const timers = stages.map((stage) =>
    setTimeout(() => {
      setStatus(stage.message);
    }, stage.delay)
  );

  return () => {
    timers.forEach((timer) => clearTimeout(timer));
  };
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
  const card = document.createElement("article");
  card.className = "semester-card";

  const semesterHeader = document.createElement("h3");
  semesterHeader.textContent = `Semester ${semesterData.semester}`;

  const courseTitle = document.createElement("h4");
  courseTitle.textContent = semesterData.course_name;

  const meta = document.createElement("p");
  meta.className = "meta";
  meta.textContent = `Credits: ${semesterData.credits} · Weekly Hours: ${semesterData.weekly_hours} · Assessment: ${semesterData.assessment_method || "Continuous + Project-based"}`;

  const topicsHeading = document.createElement("strong");
  topicsHeading.textContent = "Topics";
  topicsHeading.style.display = "block";
  topicsHeading.style.marginTop = "12px";
  topicsHeading.style.marginBottom = "8px";

  const topicsList = document.createElement("ul");
  topicsList.className = "outcomes";
  semesterData.topics.forEach((topic) => {
    const li = document.createElement("li");
    li.textContent = topic;
    topicsList.appendChild(li);
  });

  const outcomesHeading = document.createElement("strong");
  outcomesHeading.textContent = "Learning Outcomes";
  outcomesHeading.style.display = "block";
  outcomesHeading.style.marginTop = "12px";
  outcomesHeading.style.marginBottom = "8px";

  const outcomesList = document.createElement("ul");
  outcomesList.className = "outcomes";
  semesterData.learning_outcomes.forEach((outcome) => {
    const li = document.createElement("li");
    li.textContent = outcome;
    outcomesList.appendChild(li);
  });

  card.appendChild(semesterHeader);
  card.appendChild(courseTitle);
  card.appendChild(meta);
  card.appendChild(topicsHeading);
  card.appendChild(topicsList);
  card.appendChild(outcomesHeading);
  card.appendChild(outcomesList);

  return card;
}

function renderOutput(structured) {
  const output = document.getElementById("output");
  output.innerHTML = "";

  // Add learning progression roadmap
  const roadmap = document.createElement("div");
  roadmap.className = "roadmap";
  roadmap.innerHTML = `
    <h3>📘 Learning Progression Overview</h3>
    <ul>
      <li><strong>Semesters 1–2:</strong> Build strong foundations and core concepts</li>
      <li><strong>Semesters 3–4:</strong> Learn advanced techniques and domain depth</li>
      <li><strong>Semesters 5–6:</strong> Apply knowledge to real-world, industry-aligned problems</li>
    </ul>
  `;
  output.appendChild(roadmap);

  const semesters = Array.isArray(structured?.semesters) ? structured.semesters : [];
  semesters.forEach((semesterData) => {
    output.appendChild(createSemesterAccordion(semesterData, false));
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

    const skillsHeading = document.createElement("h4");
    skillsHeading.textContent = "Key Skills Gained";

    const skillsList = document.createElement("ul");
    skillsList.className = "outcomes";
    (capstone.key_skills_gained || []).forEach((item) => {
      const li = document.createElement("li");
      li.textContent = item;
      skillsList.appendChild(li);
    });

    const deliverablesHeading = document.createElement("h4");
    deliverablesHeading.textContent = "Expected Deliverables";

    capstoneCard.appendChild(title);
    capstoneCard.appendChild(description);
    capstoneCard.appendChild(skillsHeading);
    capstoneCard.appendChild(skillsList);
    capstoneCard.appendChild(deliverablesHeading);
    capstoneCard.appendChild(list);
    output.appendChild(capstoneCard);
  }

  const industrySummary = structured?.industry_readiness_summary;
  if (industrySummary) {
    const summaryCard = document.createElement("article");
    summaryCard.className = "capstone-card industry-summary";

    const summaryTitle = document.createElement("h3");
    summaryTitle.className = "capstone-title";
    summaryTitle.textContent = "🎯 Industry Readiness Summary";

    const summaryBody = document.createElement("p");
    summaryBody.textContent = industrySummary;
    summaryBody.style.lineHeight = "1.6";

    summaryCard.appendChild(summaryTitle);
    summaryCard.appendChild(summaryBody);
    output.appendChild(summaryCard);
  }
}

async function generateCurriculum() {
  const btn = document.getElementById("generateBtn");
  const loading = document.getElementById("loading");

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
  btn.innerText = "Generating...";
  loading.classList.remove("hidden");
  const stopProgressiveStatus = startProgressiveStatus();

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
    stopProgressiveStatus();
    setFormDisabled(false);
    btn.disabled = false;
    btn.innerText = "Generate Curriculum";
    loading.classList.add("hidden");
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
