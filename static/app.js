const state = {
  user: null,
  profile: null,
};
const SESSION_KEY = "health-sentinel-session";

async function fetchJson(url, options) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    let message = `Request failed: ${response.status}`;
    try {
      const body = await response.json();
      if (body.detail) {
        message = body.detail;
      }
    } catch (error) {
      console.error(error);
    }
    throw new Error(message);
  }

  return response.json();
}

function splitList(value) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function showPage(pageId) {
  document.querySelectorAll(".page").forEach((page) => {
    page.classList.toggle("active", page.id === pageId);
  });

  document.querySelectorAll(".nav-link").forEach((button) => {
    button.classList.toggle("active", button.dataset.page === pageId);
  });
}

function setRoleUi(role) {
  document.querySelectorAll(".patient-only").forEach((node) => node.classList.toggle("hidden", role !== "patient"));
  document.querySelectorAll(".doctor-only").forEach((node) => node.classList.toggle("hidden", role !== "doctor"));
  document.getElementById("coachTitle").textContent = role === "doctor" ? "Doctor AI assistant" : "Patient AI coach";
  document.getElementById("heroBadgeLabel").textContent = role === "doctor" ? "Doctor mode" : "Patient mode";
  document.getElementById("heroScore").textContent = role === "doctor" ? "Doctor" : "Patient";
}

function resetLoggedOutUi() {
  state.user = null;
  document.querySelectorAll(".patient-only, .doctor-only").forEach((node) => node.classList.add("hidden"));
  document.getElementById("sessionCard").classList.add("hidden");
  document.getElementById("heroTitle").textContent = "Patient and doctor login portal";
  document.getElementById("heroSubtitle").textContent = "Choose a role and sign in to open the correct workspace.";
  document.getElementById("heroBadgeLabel").textContent = "Portal mode";
  document.getElementById("heroScore").textContent = "Login";
  showPage("login");
}

function saveSession(user) {
  localStorage.setItem(SESSION_KEY, JSON.stringify(user));
}

function loadSavedSession() {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch (error) {
    console.error(error);
    return null;
  }
}

function clearSession() {
  localStorage.removeItem(SESSION_KEY);
}

function updateSessionCard(user) {
  const card = document.getElementById("sessionCard");
  if (!user) {
    card.classList.add("hidden");
    return;
  }
  card.classList.remove("hidden");
  document.getElementById("sessionRole").textContent = user.role === "doctor" ? "Doctor session" : "Patient session";
  document.getElementById("sessionName").textContent = user.name;
  document.getElementById("sessionEmail").textContent = user.email;
}

function renderDashboard(data) {
  document.getElementById("heroTitle").textContent = "Patient care workspace";
  document.getElementById("heroSubtitle").textContent = data.greeting;
  document.getElementById("heroScore").textContent = `${data.score.value}`;
  document.getElementById("scoreValue").textContent = data.score.value;
  document.getElementById("scoreLabel").textContent = data.score.label;
  document.getElementById("scoreInsight").textContent = data.score.insight;
  document.querySelector(".score-ring").style.setProperty("--score-angle", `${data.score.value * 3.6}deg`);

  document.getElementById("alerts").innerHTML = data.alerts
    .map(
      (alert) => `
        <div class="alert ${alert.level}">
          <strong>${alert.title}</strong>
          <p>${alert.message}</p>
        </div>
      `,
    )
    .join("");

  document.getElementById("vitalsGrid").innerHTML = data.vitals
    .map(
      (vital) => `
        <article class="metric-card">
          <strong>${vital.value}</strong>
          <p>${vital.unit}</p>
          <h4>${vital.name}</h4>
          <span class="pill ${vital.tone === "high" ? "pill-danger" : vital.tone === "warn" ? "pill-warn" : "pill-good"}">${vital.status}</span>
        </article>
      `,
    )
    .join("");

  document.getElementById("trendBars").innerHTML = data.trend
    .map((item) => {
      const height = Math.max((item.heart_rate - 55) * 6, 40);
      return `
        <div class="trend-bar">
          <span>${item.heart_rate}</span>
          <div class="trend-bar-fill" style="height:${height}px"></div>
          <small>${item.day}</small>
        </div>
      `;
    })
    .join("");

  document.getElementById("goalList").innerHTML = data.goals
    .map((goal) => {
      const percentage = Math.min(Math.round((goal.value / goal.target) * 100), 100);
      return `
        <div class="progress-row">
          <div class="progress-meta">
            <span>${goal.name}</span>
            <span>${goal.value} / ${goal.target} ${goal.unit}</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill" style="width:${percentage}%"></div>
          </div>
        </div>
      `;
    })
    .join("");

  document.getElementById("reminderList").innerHTML = data.reminders
    .map(
      (item) => `
        <div class="timeline-item">
          <strong>${item.title}</strong>
          <p class="timeline-time">${item.time}</p>
        </div>
      `,
    )
    .join("");
}

function fillProfile(profile) {
  state.profile = profile;
  const form = document.getElementById("profileForm");
  const fields = ["name", "age", "gender", "blood_group", "email", "phone", "city", "conditions", "medications", "goals"];
  fields.forEach((key) => {
    const field = form.elements.namedItem(key);
    const value = profile[key];
    field.value = Array.isArray(value) ? value.join(", ") : value;
  });
  document.getElementById("profileStatus").textContent = "Up to date";
}

function renderHealthPlan(plan) {
  document.getElementById("planHeadline").textContent = plan.headline;
  document.getElementById("planSummary").textContent = plan.summary;
  document.getElementById("planSteps").innerHTML = plan.steps
    .map(
      (step, index) => `
        <div class="plan-step">
          <strong>${index + 1}. ${step.title}</strong>
          <p>${step.description}</p>
        </div>
      `,
    )
    .join("");
}

function renderInsurance(plans) {
  document.getElementById("insuranceCards").innerHTML = plans
    .map(
      (plan) => `
        <article class="insurance-card ${plan.recommended ? "recommended" : ""}">
          <span class="pill ${plan.recommended ? "pill-good" : ""}">${plan.recommended ? "Recommended" : "Alternative"}</span>
          <h4>${plan.name}</h4>
          <p class="insurance-price">${plan.price}</p>
          <p><strong>Sum insured:</strong> ${plan.sum_insured}</p>
          <p><strong>Match score:</strong> ${plan.comparison_score ?? plan.match_score}</p>
          <p>${plan.comparison_summary ?? plan.fit_reason}</p>
          <div class="feature-list">
            ${plan.features.map((feature) => `<span class="mini-chip">${feature}</span>`).join("")}
          </div>
        </article>
      `,
    )
    .join("");
}

function renderDoctorOverview(data) {
  document.getElementById("heroTitle").textContent = "Doctor workspace";
  document.getElementById("heroSubtitle").textContent = `${data.doctor.name} | ${data.doctor.specialty} | ${data.doctor.facility}`;
  document.getElementById("doctorStats").innerHTML = data.stats
    .map(
      (item) => `
        <article class="metric-card">
          <strong>${item.value}</strong>
          <h4>${item.label}</h4>
        </article>
      `,
    )
    .join("");

  document.getElementById("doctorPatients").innerHTML = data.patients
    .map(
      (patient) => `
        <article class="patient-card">
          <div class="patient-head">
            <div>
              <h4>${patient.name}</h4>
              <p>${patient.id}</p>
            </div>
            <span class="pill ${patient.risk === "High" ? "pill-danger" : patient.risk === "Medium" ? "pill-warn" : "pill-good"}">${patient.risk} risk</span>
          </div>
          <p><strong>Last BP:</strong> ${patient.last_bp}</p>
          <p><strong>Status:</strong> ${patient.status}</p>
          <p><strong>Conditions:</strong> ${patient.conditions.join(", ")}</p>
          <p><strong>Medications:</strong> ${patient.medications.join(", ")}</p>
          <p><strong>Next visit:</strong> ${patient.next_visit}</p>
          <p>${patient.notes}</p>
        </article>
      `,
    )
    .join("");

  document.getElementById("appointmentList").innerHTML = data.appointments
    .map(
      (appointment) => `
        <div class="timeline-item">
          <strong>${appointment.time} | ${appointment.patient}</strong>
          <p class="timeline-time">${appointment.reason} | ${appointment.mode}</p>
        </div>
      `,
    )
    .join("");

  document.getElementById("doctorUpdates").innerHTML = data.updates
    .map(
      (update) => `
        <div class="update-card ${update.tone}">
          <strong>${update.patient}</strong>
          <p>${update.message}</p>
        </div>
      `,
    )
    .join("");
}

function clearChat() {
  document.getElementById("chatBox").innerHTML = "";
}

function addChatMessage(role, content) {
  const box = document.getElementById("chatBox");
  const message = document.createElement("div");
  message.className = `chat-message ${role}`;
  message.textContent = content;
  box.appendChild(message);
  box.scrollTop = box.scrollHeight;
}

async function loadPatientWorkspace() {
  const [dashboard, profile, plan, insurance, chat] = await Promise.all([
    fetchJson("/api/patient/dashboard"),
    fetchJson("/api/patient/profile"),
    fetchJson("/api/patient/health-plan"),
    fetchJson("/api/patient/insurance"),
    fetchJson("/api/patient/chat/bootstrap"),
  ]);

  renderDashboard(dashboard);
  fillProfile(profile);
  renderHealthPlan(plan);
  renderInsurance(insurance.plans);
  clearChat();
  chat.messages.forEach((message) => addChatMessage(message.role, message.content));
  document.getElementById("insuranceMessage").textContent = "Plans loaded for your current profile.";
  showPage("dashboard");
}

async function loadDoctorWorkspace() {
  const overview = await fetchJson("/api/doctor/overview");
  renderDoctorOverview(overview);
  clearChat();
  addChatMessage("assistant", "Doctor assistant ready. Ask for a patient summary, appointment prep, or follow-up checklist.");
  showPage("doctor");
}

async function loadWorkspaceForUser(user) {
  state.user = user;
  setRoleUi(user.role);
  updateSessionCard(user);
  if (user.role === "doctor") {
    await loadDoctorWorkspace();
  } else {
    await loadPatientWorkspace();
  }
}

document.querySelectorAll(".nav-link").forEach((button) => {
  button.addEventListener("click", () => {
    if (button.classList.contains("hidden")) {
      return;
    }
    showPage(button.dataset.page);
  });
});

document.getElementById("loginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const messageNode = document.getElementById("loginMessage");

  try {
    const response = await fetchJson("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({
        role: form.role.value,
        email: form.email.value,
        password: form.password.value,
      }),
    });

    messageNode.textContent = response.message;
    saveSession(response.user);
    await loadWorkspaceForUser(response.user);
  } catch (error) {
    messageNode.textContent = error.message;
  }
});

document.querySelectorAll("[data-demo]").forEach((button) => {
  button.addEventListener("click", () => {
    const form = document.getElementById("loginForm");
    const role = button.getAttribute("data-demo");
    form.role.value = role;
    form.email.value = role === "doctor" ? "doctor@proactivecare.local" : "patient@proactivecare.local";
    form.password.value = role === "doctor" ? "doctor123" : "patient123";
  });
});

document.getElementById("logoutButton").addEventListener("click", () => {
  clearSession();
  updateSessionCard(null);
  resetLoggedOutUi();
});

document.getElementById("profileForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const payload = {
    name: form.name.value,
    age: Number(form.age.value),
    gender: form.gender.value,
    blood_group: form.blood_group.value,
    email: form.email.value,
    phone: form.phone.value,
    city: form.city.value,
    conditions: splitList(form.conditions.value),
    medications: splitList(form.medications.value),
    goals: splitList(form.goals.value),
  };

  const response = await fetchJson("/api/patient/profile", {
    method: "POST",
    body: JSON.stringify(payload),
  });

  fillProfile(response.profile);
  document.getElementById("profileMessage").textContent = response.message;
});

document.getElementById("symptomForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const result = await fetchJson("/api/patient/symptoms/analyze", {
    method: "POST",
    body: JSON.stringify({
      symptoms: form.symptoms.value,
      duration_days: Number(form.duration_days.value),
      severity: form.severity.value,
    }),
  });

  document.getElementById("symptomResult").innerHTML = `
    <span class="pill ${result.risk === "High" ? "pill-danger" : result.risk === "Medium" ? "pill-warn" : "pill-good"}">${result.risk} risk</span>
    <h4>${result.severity} symptoms over ${result.duration_days} day(s)</h4>
    <p>${result.advice}</p>
  `;
});

document.getElementById("insuranceForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const response = await fetchJson("/api/patient/insurance/compare", {
    method: "POST",
    body: JSON.stringify({
      age: Number(form.age.value),
      city: form.city.value,
      budget: Number(form.budget.value),
      family_members: Number(form.family_members.value),
      conditions: splitList(form.conditions.value),
    }),
  });

  renderInsurance(response.plans);
  document.getElementById("insuranceMessage").textContent = "Insurance comparison updated.";
});

document.getElementById("chatForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const input = document.getElementById("chatInput");
  const message = input.value.trim();
  if (!message || !state.user) {
    return;
  }

  addChatMessage("user", message);
  input.value = "";

  try {
    const response = await fetchJson("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message, role: state.user.role }),
    });
    addChatMessage("assistant", response.reply);
  } catch (error) {
    addChatMessage("assistant", error.message);
  }
});

const savedUser = loadSavedSession();
if (savedUser?.role && savedUser?.email) {
  loadWorkspaceForUser(savedUser).catch((error) => {
    console.error(error);
    clearSession();
    resetLoggedOutUi();
  });
} else {
  resetLoggedOutUi();
}
