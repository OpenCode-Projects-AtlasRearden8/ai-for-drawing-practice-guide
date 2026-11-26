/* Local-only enhancements for the drawing practice guide. */
(function () {
  "use strict";

  var root = document.documentElement;
  var THEME_KEY = "drawingPracticeTheme";
  var LOG_KEY = "drawingPracticeSessions.v1";

  function safeGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (error) {
      return null;
    }
  }

  function safeSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
      return true;
    } catch (error) {
      return false;
    }
  }

  function safeRemove(key) {
    try {
      window.localStorage.removeItem(key);
      return true;
    } catch (error) {
      return false;
    }
  }

  /* Theme -------------------------------------------------------------- */

  function preferredTheme() {
    if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
      return "dark";
    }
    return "light";
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
      var label = button.querySelector("[data-theme-label]");
      if (label) {
        label.textContent = theme === "dark" ? "Light" : "Dark";
      }
      button.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    });
  }

  function initTheme() {
    var stored = safeGet(THEME_KEY);
    applyTheme(stored === "dark" || stored === "light" ? stored : preferredTheme());
    document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
      button.addEventListener("click", function () {
        var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
        safeSet(THEME_KEY, next);
      });
    });
  }

  /* Mobile navigation -------------------------------------------------- */

  function initNav() {
    var toggle = document.querySelector(".nav-toggle");
    var nav = document.getElementById("site-nav");
    if (!toggle || !nav) {
      return;
    }

    function close() {
      nav.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
    }

    toggle.addEventListener("click", function () {
      var isOpen = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        close();
      }
    });

    document.addEventListener("click", function (event) {
      if (!nav.contains(event.target) && !toggle.contains(event.target)) {
        close();
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        close();
      }
    });
  }

  /* Copy buttons for prompts and code blocks --------------------------- */

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      try {
        var ok = document.execCommand("copy");
        document.body.removeChild(area);
        ok ? resolve() : reject(new Error("Copy failed"));
      } catch (error) {
        document.body.removeChild(area);
        reject(error);
      }
    });
  }

  function initCopyButtons() {
    document.querySelectorAll("pre").forEach(function (pre) {
      if (pre.closest(".code-wrap")) {
        return;
      }
      var wrap = document.createElement("div");
      wrap.className = "code-wrap";
      pre.parentNode.insertBefore(wrap, pre);
      wrap.appendChild(pre);

      var button = document.createElement("button");
      button.type = "button";
      button.className = "copy-code";
      button.textContent = "Copy";
      button.setAttribute("aria-label", "Copy this block");
      wrap.appendChild(button);

      button.addEventListener("click", function () {
        copyText(pre.innerText).then(function () {
          button.textContent = "Copied";
          button.classList.add("is-copied");
          window.setTimeout(function () {
            button.textContent = "Copy";
            button.classList.remove("is-copied");
          }, 1600);
        }).catch(function () {
          button.textContent = "Select and copy";
          window.setTimeout(function () {
            button.textContent = "Copy";
          }, 2200);
        });
      });
    });
  }

  /* Gesture timer ------------------------------------------------------ */

  function initTimer() {
    var panel = document.getElementById("gesture-timer");
    if (!panel) {
      return;
    }

    var display = document.getElementById("timer-display");
    var status = document.getElementById("timer-status");
    var progress = document.getElementById("timer-progress-bar");
    var startButton = document.getElementById("timer-start");
    var pauseButton = document.getElementById("timer-pause");
    var resetButton = document.getElementById("timer-reset");
    var rounds = document.getElementById("timer-rounds");
    var sound = document.getElementById("timer-sound");
    var focus = document.getElementById("timer-focus");
    var presetButtons = panel.querySelectorAll("[data-timer-seconds]");

    if (!display || !status || !progress || !startButton || !pauseButton || !resetButton || !rounds) {
      return;
    }

    var state = {
      duration: 60,
      remaining: 60,
      running: false,
      endAt: 0,
      rounds: 0,
      tickId: 0,
      audioContext: null
    };

    function format(seconds) {
      var safe = Math.max(0, Math.ceil(seconds));
      var minutes = Math.floor(safe / 60);
      var rest = safe % 60;
      return String(minutes).padStart(2, "0") + ":" + String(rest).padStart(2, "0");
    }

    function render() {
      display.textContent = format(state.remaining);
      var percent = state.duration > 0 ? (state.remaining / state.duration) * 100 : 0;
      progress.style.width = Math.max(0, Math.min(100, percent)) + "%";
      rounds.textContent = String(state.rounds);
      startButton.textContent = state.running ? "Running" : state.remaining < state.duration ? "Resume" : "Start";
      pauseButton.disabled = !state.running;
      startButton.disabled = state.running;
    }

    function setStatus(message) {
      status.textContent = message;
    }

    function stopTick() {
      if (state.tickId) {
        window.clearInterval(state.tickId);
        state.tickId = 0;
      }
    }

    function beep() {
      if (!sound || !sound.checked) {
        return;
      }
      try {
        var AudioCtor = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtor) {
          return;
        }
        if (!state.audioContext) {
          state.audioContext = new AudioCtor();
        }
        var context = state.audioContext;
        if (context.state === "suspended") {
          context.resume();
        }
        [0, 0.18].forEach(function (offset) {
          var oscillator = context.createOscillator();
          var gain = context.createGain();
          oscillator.type = "sine";
          oscillator.frequency.value = 660;
          gain.gain.setValueAtTime(0.0001, context.currentTime + offset);
          gain.gain.exponentialRampToValueAtTime(0.16, context.currentTime + offset + 0.01);
          gain.gain.exponentialRampToValueAtTime(0.0001, context.currentTime + offset + 0.16);
          oscillator.connect(gain);
          gain.connect(context.destination);
          oscillator.start(context.currentTime + offset);
          oscillator.stop(context.currentTime + offset + 0.18);
        });
      } catch (error) {
        /* Sound is optional. */
      }
    }

    function complete() {
      stopTick();
      state.running = false;
      state.remaining = 0;
      state.rounds += 1;
      render();
      beep();
      var focusLabel = focus ? focus.value : "your focus";
      setStatus("Round complete. Focus was " + focusLabel + ". Reset your eyes, then start the next round.");
    }

    function tick() {
      if (!state.running) {
        return;
      }
      var remaining = (state.endAt - Date.now()) / 1000;
      if (remaining <= 0) {
        complete();
        return;
      }
      state.remaining = remaining;
      render();
    }

    function start() {
      if (state.running) {
        return;
      }
      if (state.remaining <= 0) {
        state.remaining = state.duration;
      }
      state.running = true;
      state.endAt = Date.now() + state.remaining * 1000;
      stopTick();
      state.tickId = window.setInterval(tick, 120);
      render();
      var focusLabel = focus ? focus.value : "your focus";
      setStatus("Round in progress. Focus: " + focusLabel + ".");
    }

    function pause() {
      if (!state.running) {
        return;
      }
      state.remaining = Math.max(0, (state.endAt - Date.now()) / 1000);
      state.running = false;
      stopTick();
      render();
      setStatus("Paused at " + format(state.remaining) + ".");
    }

    function reset() {
      state.running = false;
      stopTick();
      state.remaining = state.duration;
      render();
      setStatus("Ready. Choose a round length.");
    }

    function setDuration(seconds) {
      state.duration = seconds;
      state.remaining = seconds;
      state.running = false;
      stopTick();
      presetButtons.forEach(function (button) {
        button.classList.toggle("is-active", Number(button.getAttribute("data-timer-seconds")) === seconds);
      });
      render();
      setStatus("Ready. " + format(seconds) + " round selected.");
    }

    presetButtons.forEach(function (button) {
      button.addEventListener("click", function () {
        setDuration(Number(button.getAttribute("data-timer-seconds")) || 60);
      });
    });

    startButton.addEventListener("click", start);
    pauseButton.addEventListener("click", pause);
    resetButton.addEventListener("click", reset);

    if (focus) {
      focus.addEventListener("change", function () {
        if (!state.running) {
          setStatus("Focus set to " + focus.value + ". Ready when you are.");
        }
      });
    }

    render();
  }

  /* Session log -------------------------------------------------------- */

  function initLog() {
    var form = document.getElementById("session-form");
    var entriesNode = document.getElementById("log-entries");
    var emptyNode = document.getElementById("log-empty");
    var countNode = document.getElementById("log-count");
    var statusNode = document.getElementById("log-status");
    var storageNote = document.getElementById("storage-note");
    var dateInput = document.getElementById("log-date");
    var minutesInput = document.getElementById("log-minutes");
    var focusInput = document.getElementById("log-focus");
    var sawInput = document.getElementById("log-saw");
    var nextInput = document.getElementById("log-next");
    var aiInput = document.getElementById("log-ai");
    var exportJson = document.getElementById("log-export-json");
    var exportMarkdown = document.getElementById("log-export-md");
    var clearButton = document.getElementById("log-clear");

    if (!form || !entriesNode || !countNode || !statusNode) {
      return;
    }

    var storageAvailable = true;
    var sessions = [];

    function todayISO() {
      var now = new Date();
      var offset = now.getTimezoneOffset();
      return new Date(now.getTime() - offset * 60000).toISOString().slice(0, 10);
    }

    if (dateInput) {
      dateInput.value = todayISO();
    }

    function load() {
      try {
        var raw = window.localStorage.getItem(LOG_KEY);
        if (!raw) {
          sessions = [];
          return;
        }
        var parsed = JSON.parse(raw);
        sessions = Array.isArray(parsed) ? parsed.filter(function (entry) {
          return entry && typeof entry === "object";
        }) : [];
      } catch (error) {
        storageAvailable = false;
        sessions = [];
      }
    }

    function persist() {
      if (!storageAvailable) {
        return false;
      }
      try {
        window.localStorage.setItem(LOG_KEY, JSON.stringify(sessions));
        return true;
      } catch (error) {
        storageAvailable = false;
        showStorageProblem();
        return false;
      }
    }

    function showStorageProblem() {
      if (!storageNote) {
        return;
      }
      storageNote.hidden = false;
      storageNote.classList.add("is-error");
      storageNote.textContent = "This browser is blocking local storage. You can still use the timer and copy entries, but saved sessions may disappear. Try a normal (non-private) window or use a paper log.";
    }

    function setStatus(message, isError) {
      statusNode.textContent = message;
      statusNode.classList.toggle("is-error", Boolean(isError));
      if (message) {
        window.setTimeout(function () {
          if (statusNode.textContent === message) {
            statusNode.textContent = "";
            statusNode.classList.remove("is-error");
          }
        }, 3500);
      }
    }

    function makeEntry(entry) {
      var article = document.createElement("article");
      article.className = "log-entry";
      article.dataset.id = entry.id;

      var head = document.createElement("div");
      head.className = "log-entry-head";

      var focus = document.createElement("span");
      focus.className = "log-entry-focus";
      focus.textContent = entry.focus || "Practice session";
      head.appendChild(focus);

      var meta = document.createElement("span");
      meta.className = "log-entry-meta";
      meta.textContent = (entry.date || "No date") + " · " + (entry.minutes || "?") + " min";
      head.appendChild(meta);
      article.appendChild(head);

      var saw = document.createElement("p");
      saw.textContent = "Saw: " + (entry.saw || "—");
      article.appendChild(saw);

      var next = document.createElement("p");
      next.textContent = "Next: " + (entry.next || "—");
      article.appendChild(next);

      if (entry.ai) {
        var flag = document.createElement("span");
        flag.className = "log-ai-flag";
        flag.textContent = "AI used";
        article.appendChild(flag);
      }

      var actions = document.createElement("div");
      actions.className = "log-entry-actions";
      var remove = document.createElement("button");
      remove.type = "button";
      remove.className = "log-delete";
      remove.textContent = "Delete";
      remove.setAttribute("aria-label", "Delete this session");
      remove.addEventListener("click", function () {
        if (!window.confirm("Delete this saved session?")) {
          return;
        }
        sessions = sessions.filter(function (item) {
          return item.id !== entry.id;
        });
        persist();
        render();
        setStatus("Session deleted.");
      });
      actions.appendChild(remove);
      article.appendChild(actions);

      return article;
    }

    function render() {
      entriesNode.querySelectorAll(".log-entry").forEach(function (node) {
        node.remove();
      });
      countNode.textContent = "(" + sessions.length + ")";
      if (emptyNode) {
        emptyNode.hidden = sessions.length > 0;
      }
      sessions.forEach(function (entry) {
        entriesNode.appendChild(makeEntry(entry));
      });
    }

    function download(filename, text, type) {
      var blob = new Blob([text], { type: type || "text/plain;charset=utf-8" });
      var url = URL.createObjectURL(blob);
      var link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(function () {
        URL.revokeObjectURL(url);
      }, 1000);
    }

    function toMarkdown() {
      var lines = ["# Drawing practice sessions", ""];
      sessions.forEach(function (entry) {
        lines.push("## " + (entry.date || "No date"));
        lines.push("");
        lines.push("- Minutes: " + (entry.minutes || ""));
        lines.push("- Focus: " + (entry.focus || ""));
        lines.push("- One thing I saw: " + (entry.saw || ""));
        lines.push("- Next check: " + (entry.next || ""));
        lines.push("- AI used: " + (entry.ai ? "yes" : "no"));
        lines.push("");
      });
      return lines.join("\n");
    }

    load();
    if (!storageAvailable) {
      showStorageProblem();
    }
    render();

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var focus = focusInput ? focusInput.value.trim() : "";
      var saw = sawInput ? sawInput.value.trim() : "";
      var next = nextInput ? nextInput.value.trim() : "";
      var minutes = minutesInput ? Number(minutesInput.value) : 0;
      var date = dateInput ? dateInput.value : todayISO();

      if (!date || !focus || !saw || !next || !minutes || minutes < 1) {
        setStatus("Fill in date, minutes, focus, one thing you saw, and next check.", true);
        if (!focus && focusInput) {
          focusInput.focus();
        } else if (!saw && sawInput) {
          sawInput.focus();
        } else if (!next && nextInput) {
          nextInput.focus();
        }
        return;
      }

      var entry = {
        id: String(Date.now()) + "-" + Math.random().toString(36).slice(2, 8),
        date: date,
        minutes: minutes,
        focus: focus.slice(0, 120),
        saw: saw.slice(0, 500),
        next: next.slice(0, 200),
        ai: Boolean(aiInput && aiInput.checked),
        createdAt: new Date().toISOString()
      };

      sessions.unshift(entry);
      if (!persist()) {
        setStatus("Saved in this tab only. Local storage is unavailable.", true);
      } else {
        setStatus("Saved locally. Four lines are enough.");
      }
      render();

      if (focusInput) {
        focusInput.value = "";
      }
      if (sawInput) {
        sawInput.value = "";
      }
      if (nextInput) {
        nextInput.value = "";
      }
      if (aiInput) {
        aiInput.checked = false;
      }
      if (focusInput) {
        focusInput.focus();
      }
    });

    if (exportJson) {
      exportJson.addEventListener("click", function () {
        if (!sessions.length) {
          setStatus("No sessions to export yet.", true);
          return;
        }
        download("drawing-practice-sessions.json", JSON.stringify(sessions, null, 2), "application/json");
      });
    }

    if (exportMarkdown) {
      exportMarkdown.addEventListener("click", function () {
        if (!sessions.length) {
          setStatus("No sessions to export yet.", true);
          return;
        }
        download("drawing-practice-sessions.md", toMarkdown(), "text/markdown;charset=utf-8");
      });
    }

    if (clearButton) {
      clearButton.addEventListener("click", function () {
        if (!sessions.length) {
          setStatus("There are no saved sessions.", true);
          return;
        }
        if (!window.confirm("Delete all saved sessions from this browser? This cannot be undone.")) {
          return;
        }
        sessions = [];
        safeRemove(LOG_KEY);
        render();
        setStatus("All saved sessions deleted.");
      });
    }
  }

  function init() {
    initTheme();
    initNav();
    initCopyButtons();
    initTimer();
    initLog();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
