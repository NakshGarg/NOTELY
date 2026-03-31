const API_BASE_URL =
  window.location.protocol.startsWith("http") && window.location.port === "8000"
    ? window.location.origin
    : "http://127.0.0.1:8000";

const roleScreen = document.getElementById("roleScreen");
const authScreen = document.getElementById("authScreen");
const appScreen = document.getElementById("appScreen");

const roleButtons = document.querySelectorAll("[data-role]");
const authTag = document.getElementById("authTag");
const authHeadline = document.getElementById("authHeadline");
const authCopy = document.getElementById("authCopy");
const formModeTag = document.getElementById("formModeTag");
const formTitle = document.getElementById("formTitle");
const submitBtn = document.getElementById("submitBtn");
const toggleAuth = document.getElementById("toggleAuth");
const switchLabel = document.getElementById("switchLabel");
const signupFields = document.querySelectorAll("[data-signup]");
const studentOnlyFields = document.querySelectorAll(".student-only");
const authForm = document.getElementById("authForm");
const backBtn = document.getElementById("backBtn");

const avatar = document.getElementById("avatar");
const profileName = document.getElementById("profileName");
const profileRole = document.getElementById("profileRole");
const nav = document.getElementById("nav");
const pageTag = document.getElementById("pageTag");
const pageTitle = document.getElementById("pageTitle");
const today = document.getElementById("today");
const heroTag = document.getElementById("heroTag");
const heroTitle = document.getElementById("heroTitle");
const heroText = document.getElementById("heroText");
const statNotes = document.getElementById("statNotes");
const statSummaries = document.getElementById("statSummaries");
const statUploads = document.getElementById("statUploads");
const modeChip = document.getElementById("modeChip");
const overviewGrid = document.getElementById("overviewGrid");
const notesTag = document.getElementById("notesTag");
const notesHeading = document.getElementById("notesHeading");
const filterChip = document.getElementById("filterChip");
const notesGrid = document.getElementById("notesGrid");
const uploadPanel = document.getElementById("uploadPanel");
const uploadForm = document.getElementById("uploadForm");
const uploadStatus = document.getElementById("uploadStatus");

const dashboardView = document.getElementById("dashboardView");
const noteView = document.getElementById("noteView");
const backToDashboard = document.getElementById("backToDashboard");
const noteSubject = document.getElementById("noteSubject");
const noteTitle = document.getElementById("noteTitle");
const noteMeta = document.getElementById("noteMeta");
const noteDetails = document.getElementById("noteDetails");
const noteContent = document.getElementById("noteContent");
const toolButtons = document.querySelectorAll("[data-tool]");
const toolStatus = document.getElementById("toolStatus");
const toolOutput = document.getElementById("toolOutput");

const summaryFile = document.getElementById("summaryFile");
const summaryText = document.getElementById("summaryText");
const summaryPreview = document.getElementById("summaryPreview");
const generateSummary = document.getElementById("generateSummary");
const clearSummary = document.getElementById("clearSummary");
const summaryBox = document.getElementById("summaryBox");

const openSidebar = document.getElementById("openSidebar");
const closeSidebar = document.getElementById("closeSidebar");
const sidebar = document.getElementById("sidebar");
const chatToggle = document.getElementById("chatToggle");
const chatPanel = document.getElementById("chatPanel");
const chatClose = document.getElementById("chatClose");
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const messages = document.getElementById("messages");

const tools = {
  summary: {
    endpoint: "/api/summarize",
    pdfEndpoint: "/api/pdf/summarize",
    label: "Rapid recap"
  },
  questions: {
    endpoint: "/api/important-questions",
    pdfEndpoint: "/api/pdf/important-questions",
    label: "Exam Ace questions"
  },
  quiz: {
    endpoint: "/api/quiz",
    pdfEndpoint: "/api/pdf/quiz",
    label: "Quiz builder"
  },
  story: {
    endpoint: "/api/story-explanation",
    pdfEndpoint: "/api/pdf/story-explanation",
    label: "Memory storyline"
  }
};

const state = {
  selectedRole: null,
  authMode: "login",
  currentView: "dashboard",
  currentNoteId: null,
  summaryPdfFile: null,
  user: {
    name: "Guest Scholar",
    email: "",
    role: "",
    course: "B.Tech",
    semester: "Semester 4",
    roll: "N/A"
  },
  notes: []
};

function showScreen(screenId) {
  const screens = [roleScreen, authScreen, appScreen];

  screens.forEach(screen => {
    screen.classList.toggle("active", screen.id === screenId);
  });
}

function formatDate() {
  return new Date().toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric"
  });
}

function getRoleLabel(role) {
  return role === "teacher" ? "Teacher Workspace" : "Student Workspace";
}

function getVisibleNotes() {
  return state.notes;
}

function getCurrentNote() {
  return state.notes.find(note => note.id === state.currentNoteId) || null;
}

function setRole(role) {
  state.selectedRole = role;
  state.user.role = role;
  state.user.name = role === "teacher" ? "Teacher Portal" : "Student Scholar";
  state.user.course = role === "teacher" ? "Faculty Workspace" : "B.Tech CSE";
  state.user.semester = role === "teacher" ? "All Semesters" : "Semester 4";
  state.user.roll = role === "teacher" ? "Faculty ID" : "2026CSE014";

  authTag.textContent = role === "teacher" ? "Teacher Access" : "Student Access";
  authHeadline.textContent =
    role === "teacher" ? "Manage your teaching dashboard" : "Open your scholar dashboard";
  authCopy.textContent =
    role === "teacher"
      ? "Upload notes, manage study material, and prepare revision support for every class."
      : "Track semester notes, quick summaries, and organized study resources in one place.";

  studentOnlyFields.forEach(field => {
    const shouldHide = role !== "student" || state.authMode === "login";
    field.classList.toggle("hidden", shouldHide);
  });
}

function updateAuthMode() {
  const signingUp = state.authMode === "signup";

  formModeTag.textContent = signingUp ? "Signup" : "Login";
  formTitle.textContent = signingUp ? "Create your access" : "Welcome back";
  submitBtn.textContent = signingUp ? "Create Account" : "Login";
  switchLabel.textContent = signingUp ? "Already have an account?" : "Need an account?";
  toggleAuth.textContent = signingUp ? "Switch to Login" : "Switch to Signup";

  signupFields.forEach(field => {
    const isStudentField = field.classList.contains("student-only");
    const shouldHide = !signingUp || (isStudentField && state.selectedRole !== "student");
    field.classList.toggle("hidden", shouldHide);
  });
}

function buildNav() {
  const items =
    state.selectedRole === "teacher"
      ? [
          { id: "dashboard", label: "Teacher Dashboard" },
          { id: "uploads", label: "Uploads" },
          { id: "logout", label: "Change Role" }
        ]
      : [
          { id: "dashboard", label: "Student Dashboard" },
          { id: "notes", label: "My Notes" },
          { id: "logout", label: "Change Role" }
        ];

  nav.innerHTML = "";

  items.forEach(item => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = item.label;
    button.classList.toggle("active", item.id === state.currentView);
    button.addEventListener("click", () => handleNav(item.id));
    nav.appendChild(button);
  });
}

function renderOverview() {
  const rows =
    state.selectedRole === "teacher"
      ? [
          ["Role", "Teacher Dashboard"],
          ["Focus", "Upload and manage notes"],
          ["Coverage", "All semesters"],
          ["Status", "Ready to share material"],
          ["Uploads", `${state.notes.length} total notes`],
          ["Support", "Gemini AI tools connected"]
        ]
      : [
          ["Role", "Student Dashboard"],
          ["Course", state.user.course],
          ["Semester", state.user.semester],
          ["Roll Number", state.user.roll],
          ["Notes Ready", `${getVisibleNotes().length} subjects`],
          ["Support", "Gemini AI tools connected"]
        ];

  overviewGrid.innerHTML = rows
    .map(
      ([label, value]) => `
        <div>
          <span>${label}</span>
          <strong>${value}</strong>
        </div>
      `
    )
    .join("");
}

function renderNotes() {
  const notes = getVisibleNotes();

  if (!notes.length) {
    notesGrid.innerHTML = `
      <article class="note-card">
        <div>
          <p class="tag">No Notes Yet</p>
          <h3>${
            state.selectedRole === "teacher"
              ? "Start sharing material"
              : "Nothing shared for your dashboard yet"
          }</h3>
        </div>
        <p>${
          state.selectedRole === "teacher"
            ? "Upload your first note and it will appear here for both teacher and student dashboards."
            : "Ask your teacher to upload notes for your semester, then refresh this dashboard."
        }</p>
      </article>
    `;
    return;
  }

  notesGrid.innerHTML = notes
    .map(
      note => `
        <article class="note-card" data-note-id="${note.id}">
          <div>
            <p class="tag">${note.subject}</p>
            <h3>${note.title}</h3>
          </div>
          <p>${note.text}</p>
          <div class="meta">
            <span>${note.semester}</span>
            <span>${note.faculty}</span>
          </div>
          <button class="btn btn-secondary sm" type="button">Open Note</button>
        </article>
      `
    )
    .join("");

  document.querySelectorAll("[data-note-id]").forEach(card => {
    card.addEventListener("click", () => openNote(card.dataset.noteId));
  });
}

function renderDashboard() {
  const notes = getVisibleNotes();
  const summaryCount = Math.max(1, Math.min(notes.length, 3));

  avatar.textContent = (state.user.name || "U").charAt(0).toUpperCase();
  profileName.textContent = state.user.name;
  profileRole.textContent = getRoleLabel(state.selectedRole);
  today.textContent = formatDate();
  pageTag.textContent = "Dashboard";
  pageTitle.textContent = state.selectedRole === "teacher" ? "Teacher Dashboard" : "Student Dashboard";
  heroTag.textContent = state.selectedRole === "teacher" ? "Teaching Workspace" : "Learning Workspace";
  heroTitle.textContent =
    state.selectedRole === "teacher"
      ? "Organize and upload notes for every class."
      : "Study inside a structured note system.";
  heroText.textContent =
    state.selectedRole === "teacher"
      ? "Keep semester notes ready, update material quickly, and support students with cleaner resources."
      : "Move faster with organized resources, summaries, and note tools.";
  statNotes.textContent = String(notes.length);
  statSummaries.textContent = String(summaryCount);
  statUploads.textContent = String(state.notes.length);
  modeChip.textContent = state.selectedRole === "teacher" ? "Faculty Mode" : "Student Mode";
  notesTag.textContent = state.selectedRole === "teacher" ? "Uploaded Notes" : "Notes";
  notesHeading.textContent =
    state.selectedRole === "teacher" ? "Manage Shared Material" : "Semester Notes";
  filterChip.textContent = state.selectedRole === "teacher" ? "All Students" : state.user.semester;
  uploadPanel.classList.toggle("hidden", state.selectedRole !== "teacher");

  renderOverview();
  renderNotes();
  buildNav();
}

function openDashboard() {
  state.currentView = "dashboard";
  dashboardView.classList.remove("hidden");
  noteView.classList.add("hidden");
  renderDashboard();
}

function updateSummaryPreview(note) {
  if (state.summaryPdfFile) {
    summaryPreview.classList.remove("hidden");
    summaryPreview.innerHTML = `<span>Selected PDF</span><strong>${state.summaryPdfFile.name}</strong>`;
    return;
  }

  if (!note) {
    summaryPreview.classList.add("hidden");
    summaryPreview.innerHTML = "";
    return;
  }

  summaryPreview.classList.remove("hidden");
  summaryPreview.innerHTML = `<span>Loaded from note</span><strong>${note.title}</strong>`;
}

function openNote(noteId) {
  const note = state.notes.find(item => item.id === noteId);
  if (!note) {
    return;
  }

  state.currentNoteId = noteId;

  noteSubject.textContent = note.subject;
  noteTitle.textContent = note.title;
  noteMeta.textContent = `${note.faculty} | ${note.semester}`;
  noteDetails.innerHTML = `
    <div><span>Course</span><strong>${note.course}</strong></div>
    <div><span>Shared By</span><strong>${note.teacher_email || note.faculty}</strong></div>
    <div><span>Faculty</span><strong>${note.faculty}</strong></div>
    <div><span>Semester</span><strong>${note.semester}</strong></div>
  `;
  noteContent.textContent = note.text;

  toolStatus.textContent = "Choose a tool to transform this note.";
  toolOutput.textContent = "";

  state.summaryPdfFile = null;
  summaryFile.value = "";
  summaryText.value = note.text;
  summaryBox.classList.add("hidden");
  summaryBox.textContent = "";
  updateSummaryPreview(note);

  dashboardView.classList.add("hidden");
  noteView.classList.remove("hidden");
  buildNav();
}

function handleNav(view) {
  if (view === "logout") {
    state.currentView = "dashboard";
    state.currentNoteId = null;
    state.selectedRole = null;
    state.notes = [];
    state.summaryPdfFile = null;
    authForm.reset();
    showScreen("roleScreen");
    return;
  }

  state.currentView = view;
  openDashboard();

  if (view === "uploads") {
    uploadPanel.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

function handleRoleSelection(role) {
  setRole(role);
  updateAuthMode();
  showScreen("authScreen");
}

async function parseJson(response) {
  return response.json().catch(() => ({}));
}

async function sendJson(endpoint, payload) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });

  const data = await parseJson(response);

  if (!response.ok) {
    throw new Error(data.detail || "Request failed. Check whether the backend is running.");
  }

  return data;
}

async function sendFile(endpoint, file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    body: formData
  });

  const data = await parseJson(response);

  if (!response.ok) {
    throw new Error(data.detail || "PDF request failed. Check whether the backend is running.");
  }

  return data;
}

async function callAiEndpoint(endpoint, text) {
  const data = await sendJson(endpoint, { text });
  return data.result || "No result returned.";
}

async function callPdfAiEndpoint(endpoint, file) {
  const data = await sendFile(endpoint, file);
  return data.result || "No result returned.";
}

async function fetchPdfFile(url, fallbackName = "note.pdf") {
  const response = await fetch(`${API_BASE_URL}${url}`);

  if (!response.ok) {
    throw new Error("Could not load the PDF attached to this note.");
  }

  const blob = await response.blob();
  return new File([blob], fallbackName, {
    type: blob.type || "application/pdf"
  });
}

async function loadNotes() {
  if (!state.selectedRole) {
    return;
  }

  const params = new URLSearchParams({ role: state.selectedRole });

  if (state.selectedRole === "student" && state.user.semester) {
    params.set("semester", state.user.semester);
  }

  const response = await fetch(`${API_BASE_URL}/api/notes?${params.toString()}`);
  const data = await parseJson(response);

  if (!response.ok) {
    throw new Error(data.detail || "Could not load notes from the backend.");
  }

  state.notes = Array.isArray(data.notes) ? data.notes : [];
}

async function authenticateUser(formData) {
  const payload = {
    role: state.selectedRole,
    email: String(formData.get("email") || "").trim(),
    password: String(formData.get("password") || "").trim()
  };

  if (state.authMode === "signup") {
    payload.name = String(formData.get("name") || "").trim();
    payload.roll_no = String(formData.get("roll") || "").trim();
    payload.semester = String(formData.get("semester") || "").trim();
    payload.course = String(formData.get("course") || "").trim();
  }

  const endpoint = state.authMode === "signup" ? "/api/auth/signup" : "/api/auth/login";
  const data = await sendJson(endpoint, payload);
  return data.user;
}

function setToolButtonsDisabled(disabled) {
  toolButtons.forEach(button => {
    button.disabled = disabled;
  });
}

roleButtons.forEach(button => {
  button.addEventListener("click", () => handleRoleSelection(button.dataset.role));
});

toggleAuth.addEventListener("click", () => {
  state.authMode = state.authMode === "login" ? "signup" : "login";
  updateAuthMode();
});

backBtn.addEventListener("click", () => {
  state.selectedRole = null;
  showScreen("roleScreen");
});

authForm.addEventListener("submit", async event => {
  event.preventDefault();

  const formData = new FormData(authForm);

  try {
    submitBtn.disabled = true;
    submitBtn.textContent = state.authMode === "signup" ? "Creating Account..." : "Logging In...";

    const user = await authenticateUser(formData);

    state.user.name =
      user.name || (state.selectedRole === "teacher" ? "Teacher Portal" : "Student Scholar");
    state.user.email = user.email || "";
    state.user.course =
      user.course || (state.selectedRole === "teacher" ? "Faculty Workspace" : state.user.course);
    state.user.roll = user.roll_no || (state.selectedRole === "teacher" ? "Faculty ID" : state.user.roll);
    state.user.semester =
      user.semester || (state.selectedRole === "teacher" ? "All Semesters" : state.user.semester);

    await loadNotes();
    showScreen("appScreen");
    openDashboard();
    authForm.reset();
  } catch (error) {
    uploadStatus.textContent = "";
    alert(error.message);
  } finally {
    submitBtn.disabled = false;
    updateAuthMode();
  }
});

uploadForm.addEventListener("submit", async event => {
  event.preventDefault();

  const title = document.getElementById("uTitle").value.trim();
  const subject = document.getElementById("uSubject").value.trim();
  const course = document.getElementById("uCourse").value.trim();
  const semester = document.getElementById("uSemester").value.trim();
  const faculty = document.getElementById("uFaculty").value.trim();
  const file = document.getElementById("uFile").files[0];
  const text = document.getElementById("uText").value.trim();

  const formData = new FormData();
  formData.append("teacher_email", state.user.email);
  formData.append("title", title);
  formData.append("subject", subject);
  formData.append("course", course);
  formData.append("semester", semester);
  formData.append("faculty", faculty);
  formData.append("text", text);

  if (file) {
    formData.append("file", file);
  }

  try {
    uploadStatus.textContent = "Uploading note to the shared backend...";

    const response = await fetch(`${API_BASE_URL}/api/notes/upload`, {
      method: "POST",
      body: formData
    });

    const data = await parseJson(response);

    if (!response.ok) {
      throw new Error(data.detail || "Could not upload this note.");
    }

    await loadNotes();
    uploadStatus.textContent = `Uploaded "${title}" successfully.${file ? ` PDF attached: ${file.name}.` : ""}`;
    uploadForm.reset();
    renderDashboard();
  } catch (error) {
    uploadStatus.textContent = error.message;
  }
});

backToDashboard.addEventListener("click", () => {
  openDashboard();
});

toolButtons.forEach(button => {
  button.addEventListener("click", async () => {
    const note = getCurrentNote();
    const toolName = button.dataset.tool;
    const tool = tools[toolName];

    if (!note) {
      toolStatus.textContent = "Open a note first to use the study assistant.";
      return;
    }

    try {
      setToolButtonsDisabled(true);
      toolStatus.textContent = `${tool.label} is being generated from the backend...`;
      toolOutput.textContent = "";

      const attachedPdf =
        state.summaryPdfFile ||
        (note.pdf_url ? await fetchPdfFile(note.pdf_url, note.pdf_original_name || `${note.title}.pdf`) : null);

      const result = attachedPdf
        ? await callPdfAiEndpoint(tool.pdfEndpoint, attachedPdf)
        : await callAiEndpoint(tool.endpoint, note.text);

      toolStatus.textContent = `${tool.label} is ready for ${note.subject}.${attachedPdf ? " PDF mode used." : ""}`;
      toolOutput.textContent = result;
    } catch (error) {
      toolStatus.textContent = `Could not generate ${tool.label.toLowerCase()}.`;
      toolOutput.textContent = error.message;
    } finally {
      setToolButtonsDisabled(false);
    }
  });
});

summaryFile.addEventListener("change", event => {
  state.summaryPdfFile = event.target.files[0] || null;
  updateSummaryPreview(getCurrentNote());
});

summaryText.addEventListener("input", () => {
  const currentNote = getCurrentNote();

  if (!summaryText.value.trim()) {
    updateSummaryPreview(currentNote);
    return;
  }

  summaryPreview.classList.remove("hidden");

  if (state.summaryPdfFile) {
    summaryPreview.innerHTML = `<span>Selected PDF</span><strong>${state.summaryPdfFile.name}</strong>`;
    return;
  }

  summaryPreview.innerHTML = currentNote
    ? `<span>Summary source</span><strong>${currentNote.title}</strong>`
    : "<span>Summary source</span><strong>Custom pasted text</strong>";
});

generateSummary.addEventListener("click", async () => {
  const text = summaryText.value.trim();

  if (!text && !state.summaryPdfFile) {
    summaryBox.classList.remove("hidden");
    summaryBox.textContent = "Paste some note text first, open a note, or upload a PDF.";
    return;
  }

  try {
    generateSummary.disabled = true;
    clearSummary.disabled = true;
    summaryBox.classList.remove("hidden");
    summaryBox.textContent = "Generating summary from the backend...";

    const result = state.summaryPdfFile
      ? await callPdfAiEndpoint("/api/pdf/summarize", state.summaryPdfFile)
      : await callAiEndpoint("/api/summarize", text);

    summaryBox.textContent = result;
  } catch (error) {
    summaryBox.textContent = error.message;
  } finally {
    generateSummary.disabled = false;
    clearSummary.disabled = false;
  }
});

clearSummary.addEventListener("click", () => {
  const currentNote = getCurrentNote();

  state.summaryPdfFile = null;
  summaryFile.value = "";
  summaryText.value = currentNote ? currentNote.text : "";
  summaryBox.classList.add("hidden");
  summaryBox.textContent = "";
  updateSummaryPreview(currentNote);
});

openSidebar.addEventListener("click", () => {
  sidebar.classList.add("open");
});

closeSidebar.addEventListener("click", () => {
  sidebar.classList.remove("open");
});

chatToggle.addEventListener("click", () => {
  chatPanel.classList.toggle("hidden");
});

chatClose.addEventListener("click", () => {
  chatPanel.classList.add("hidden");
});

function addMessage(text, type) {
  const bubble = document.createElement("div");
  bubble.className = `bubble ${type}`;
  bubble.textContent = text;
  messages.appendChild(bubble);
  messages.scrollTop = messages.scrollHeight;
}

chatForm.addEventListener("submit", event => {
  event.preventDefault();

  const question = chatInput.value.trim();
  if (!question) {
    return;
  }

  addMessage(question, "user");
  addMessage(
    "Use the note tools on the right to generate summaries, important questions, stories, and quizzes from your selected note.",
    "bot"
  );
  chatInput.value = "";
});

updateAuthMode();
showScreen("roleScreen");
