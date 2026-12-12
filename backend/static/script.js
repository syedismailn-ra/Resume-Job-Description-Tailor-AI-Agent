const $ = (id) => document.getElementById(id);
const stageNames = [
  ["▤", "JD Analysis"], ["⌕", "Resume Match"], ["✎", "Rewrite Bullets"],
  ["✉", "Cover Letter"], ["◎", "Critic Review"], ["⟳", "Revision"],
  ["?", "Interview Questions"]
];
let pollHandle = null;


// Handle resume file selection
$("resumeFile").addEventListener("change", (event) => {
  const file = event.target.files[0];

  if (file) {
    $("fileName").textContent = file.name;

    // Hide upload box and show selected file
    document.querySelector(".upload-dropzone").classList.add("hidden");
    $("selectedFileInfo").classList.remove("hidden");
  }
});

// Remove selected resume file
$("removeResumeFile").addEventListener("click", () => {
  $("resumeFile").value = "";

  // Hide selected file and show upload box again
  $("selectedFileInfo").classList.add("hidden");
  document.querySelector(".upload-dropzone").classList.remove("hidden");
});



// Switch between paste-text and file-upload modes
document.querySelectorAll('input[name="resumeMode"]').forEach((radio) => {
  radio.addEventListener("change", () => {
    const selectedMode = document.querySelector(
      'input[name="resumeMode"]:checked'
    ).value;

    if (selectedMode === "text") {
      $("resumeTextOption").classList.remove("hidden");
      $("resumeUploadOption").classList.add("hidden");
    } else {
      $("resumeTextOption").classList.add("hidden");
      $("resumeUploadOption").classList.remove("hidden");
    }
  });
});


function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  }[char]));
}
function chips(items, css = "") {
  if (!items || !items.length) return '<span class="muted">None identified</span>';
  return items.map(item => {
    const text = typeof item === "string" ? item : item.skill;
    return `<span class="chip ${css}">${escapeHtml(text)}</span>`;
  }).join("");
}
function stageMarkup(stages = []) {
  return stageNames.map(([symbol, name]) => {
    const found = stages.find(s => s.name === name);
    const status = found?.status || "pending";
    const cls = status === "completed" ? "done" : status === "running" ? "active" : "";
    return `<div class="stage ${cls}"><span class="symbol">${symbol}</span>${escapeHtml(name)}</div>`;
  }).join("");
}
function showError(message) {
  $("errorMessage").textContent = message;
  $("errorMessage").classList.remove("hidden");
}
function hideError() {
  $("errorMessage").classList.add("hidden");
}
function renderResults(data, shouldScroll = true) {
  const jd = data.jd_analysis || {};
  const match = data.match_analysis || {};
  const rewritten = data.rewritten_resume || {};
  const critic = data.critic_review || {};
  const interview = data.interview_questions?.questions || [];

  $("jdCard").innerHTML = `
    <h2 class="card-title">▤ JD Keyword Summary</h2>
    <div class="two-columns">
      <div><h3>Seniority level</h3><span class="chip">${escapeHtml(jd.seniority_level || "Not specified")}</span>
        <h3>Top keywords</h3>${chips(jd.top_keywords)}
        <h3>Tools & technologies</h3>${chips(jd.tools_and_technologies)}
      </div>
      <div><h3>Must-have skills</h3>${chips(jd.must_have_skills, "green")}
        <h3>Preferred skills</h3>${chips(jd.nice_to_have_skills)}
      </div>
    </div>
    <h3>Responsibilities</h3><ul>${(jd.responsibilities || []).map(x => `<li>${escapeHtml(x)}</li>`).join("")}</ul>`;

  $("matchCard").innerHTML = `
    <h2 class="card-title">⌕ Resume Match Analysis</h2>
    <div class="score-wrap"><div class="score">${Number(match.match_score ?? 0)}<small>/100</small></div>
      <p class="muted">${escapeHtml(match.score_method || "")}</p></div>
    <div class="skill-columns">
      <div><h3>✓ Matched skills</h3>${chips(match.matched_skills, "green")}</div>
      <div><h3>⚠ Missing skills</h3>${chips(match.missing_skills, "red")}</div>
      <div><h3>△ Weak skills</h3>${chips(match.weak_skills || [])}</div>
    </div><p class="muted">${escapeHtml(match.disclaimer || "")}</p>`;

  const bullets = rewritten.rewritten_bullets || [];
  $("bulletsCard").innerHTML = `
    <h2 class="card-title">✎ Rewritten Resume Bullets</h2>
    ${bullets.length ? bullets.map((b, i) => `
      <div class="item"><div class="label">Bullet ${i + 1}</div>
        <p><b>Original:</b> ${escapeHtml(b.original)}</p>
        <p><b>Rewritten:</b> ${escapeHtml(b.rewritten)}</p>
        <p class="muted"><i>${escapeHtml(b.reason)}</i></p></div>`).join("") :
      '<p class="muted">No clear resume bullets were available to rewrite. Review the factuality notes.</p>'}
    ${(rewritten.factuality_notes || []).map(n => `<p class="muted">⚠ ${escapeHtml(n)}</p>`).join("")}
    ${rewritten.profile_summary ? `<h3>Suggested profile summary</h3><p>${escapeHtml(rewritten.profile_summary)}</p>` : ""}
    <button class="copy" data-copy="bullets">Copy rewritten bullets</button>`;

  $("coverCard").innerHTML = `
    <h2 class="card-title">✉ Cover Letter</h2>
    <div class="letter" id="letterText">${escapeHtml(data.cover_letter || "")}</div>
    <button class="copy" data-copy="letter">Copy cover letter</button>`;

  $("criticCard").innerHTML = `
    <h2 class="card-title">◎ Critic Review</h2>
    <div class="score-wrap"><div class="score">${Number(critic.score ?? 0)}<small>/10</small></div>
      <span class="chip ${critic.pass ? "green" : "red"}">${critic.pass ? "Review passed" : "Needs attention"}</span>
      <p>${escapeHtml(critic.summary || "")}</p></div>
    <div class="two-columns">
      <div><h3>Issues found</h3><ul>${(critic.issues_found || []).map(x => `<li>${escapeHtml(x)}</li>`).join("")}</ul></div>
      <div><h3>Suggestions</h3><ul>${(critic.suggestions || []).map(x => `<li>${escapeHtml(x)}</li>`).join("")}</ul></div>
    </div>
    ${(critic.unsupported_claims || []).length ? `<h3>Unsupported claims to check</h3><ul>${critic.unsupported_claims.map(x => `<li>${escapeHtml(x)}</li>`).join("")}</ul>` : ""}
    <p class="muted">Revision attempts: ${Number(data.revision_count || 0)}</p>`;

  $("interviewCard").innerHTML = `
    <h2 class="card-title">? Likely Interview Questions</h2>
    ${interview.map((q, i) => `<div class="item">
      <div class="label">Question ${i + 1} · ${escapeHtml(q.category || "General")}</div>
      <p><b>${escapeHtml(q.question)}</b></p>
      <p><b>Why asked:</b> ${escapeHtml(q.why_asked)}</p>
      <p><b>Preparation hint:</b> ${escapeHtml(q.preparation_hint)}</p>
    </div>`).join("")}`;

  $("disclaimerText").textContent = data.disclaimer || "Verify every AI-generated statement before using it.";
  $("results").classList.remove("hidden");

if (shouldScroll) {
  $("results").scrollIntoView({ behavior: "smooth", block: "start" });
}
}


function renderLiveResults(job) {
  const outputs = {};

  // Collect outputs from stages that have finished.
  (job.stages || []).forEach(stage => {
    if (stage.output !== undefined) {
      outputs[stage.name] = stage.output;
    }
  });

  // Nothing to display yet.
  if (Object.keys(outputs).length === 0) {
    return;
  }

  const revision = outputs["Revision"] || {};

  // Build the same structure used by the existing results renderer.
  const liveData = {
    jd_analysis: outputs["JD Analysis"],
    match_analysis: outputs["Resume Match"],
    rewritten_resume:
      revision.rewritten_resume || outputs["Rewrite Bullets"],
    cover_letter:
      revision.cover_letter || outputs["Cover Letter"],
    critic_review:
      revision.critic_review || outputs["Critic Review"],
    interview_questions: outputs["Interview Questions"],
    revision_count: revision.attempt || 0,
    disclaimer:
      "AI-generated content is a draft. Verify every statement before using it."
  };

  // Render available outputs without repeatedly scrolling.
  renderResults(liveData, false);
}


async function pollJob(jobId) {
  try {
    const response = await fetch(`/api/jobs/${jobId}`);
    const job = await response.json();
    if (!response.ok) throw new Error(job.detail || "Could not retrieve job status.");

    $("progressBar").style.width = `${job.progress || 0}%`;
    $("progressText").textContent = `${job.progress || 0}%`;
    $("stageList").innerHTML = stageMarkup(job.stages);
    $("currentMessage").textContent = `${job.current_stage || "Working"} — ${
      (job.stages || []).find(s => s.name === job.current_stage)?.message || job.status
    }`;
    // Display each agent's output as soon as it becomes available.
    renderLiveResults(job);

    if (job.status === "completed") {
      clearInterval(pollHandle);
      $("runButton").disabled = false;
      $("runButton").textContent = "🚀 Run Agent Pipeline";
      renderResults(job.result);
    } else if (job.status === "failed") {
      clearInterval(pollHandle);
      $("runButton").disabled = false;
      $("runButton").textContent = "🚀 Run Agent Pipeline";
      showError(job.error || "The pipeline failed. Check the terminal for details.");
    }
  } catch (error) {
    clearInterval(pollHandle);
    $("runButton").disabled = false;
    $("runButton").textContent = "🚀 Run Agent Pipeline";
    showError(error.message);
  }
}


$("runButton").addEventListener("click", async () => {
  hideError();
  $("results").classList.add("hidden");

  const selectedMode = document.querySelector(
    'input[name="resumeMode"]:checked'
  ).value;

  const job_description = $("jobDescription").value.trim();
  const target_role = $("targetRole").value.trim();

  // Validate the job description.
  if (job_description.length < 80) {
    showError("Please enter a complete job description (at least 80 characters).");
    return;
  }

  let endpoint;
  let requestOptions;

  // OPTION 1: Resume pasted as text.
  if (selectedMode === "text") {
    const resume = $("resume").value.trim();

    if (resume.length < 80) {
      showError("Please enter a complete resume (at least 80 characters).");
      return;
    }

    endpoint = "/api/analyze";

    requestOptions = {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        resume,
        job_description,
        target_role
      })
    };
  }

  // OPTION 2: Resume uploaded as PDF or DOCX.
  else {
    const file = $("resumeFile").files[0];

    if (!file) {
      showError("Please upload your resume first.");
      return;
    }

    endpoint = "/api/analyze-upload";

    const formData = new FormData();
    formData.append("resume_file", file);
    formData.append("job_description", job_description);
    formData.append("target_role", target_role);

    requestOptions = {
      method: "POST",
      body: formData
    };
  }

  // Start the pipeline.
  $("runButton").disabled = true;
  $("runButton").textContent = "⏳ Starting agents...";
  $("progressPanel").classList.remove("hidden");
  $("progressBar").style.width = "0%";
  $("progressText").textContent = "0%";
  $("stageList").innerHTML = stageMarkup();
  $("currentMessage").textContent = "Submitting your application data...";

  try {
    const response = await fetch(endpoint, requestOptions);
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || "Could not start pipeline.");
    }

    $("runButton").textContent = "⏳ Agents are working...";

    if (pollHandle) clearInterval(pollHandle);

    await pollJob(payload.job_id);

    pollHandle = setInterval(() => {
      pollJob(payload.job_id);
    }, 1800);

  } catch (error) {
    $("runButton").disabled = false;
    $("runButton").textContent = "🚀 Run Agent Pipeline";
    showError(error.message);
  }
});


document.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-copy]");
  if (!button) return;
  let text = "";
  if (button.dataset.copy === "letter") {
    text = $("letterText")?.innerText || "";
  } else {
    text = [...document.querySelectorAll("#bulletsCard .item")]
      .map(item => item.innerText).join("\n\n");
  }
  try {
    await navigator.clipboard.writeText(text);
    button.textContent = "Copied!";
    setTimeout(() => button.textContent = button.dataset.copy === "letter" ? "Copy cover letter" : "Copy rewritten bullets", 1500);
  } catch {
    showError("Clipboard access was blocked by the browser.");
  }
});
