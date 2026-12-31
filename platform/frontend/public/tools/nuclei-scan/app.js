(function () {
  "use strict";

  var target = document.getElementById("target");
  var templateScope = document.getElementById("template-scope");
  var templateField = document.getElementById("template-field");
  var template = document.getElementById("template");
  var runner = document.getElementById("runner");
  var severity = document.getElementById("severity");
  var rate = document.getElementById("rate");
  var concurrency = document.getElementById("concurrency");
  var timeout = document.getElementById("timeout");
  var reportJsonl = document.getElementById("report-jsonl");
  var omitRaw = document.getElementById("omit-raw");
  var command = document.getElementById("command");
  var copy = document.getElementById("copy");
  var copyState = document.getElementById("copy-state");
  var auth = document.getElementById("auth");
  var disposable = document.getElementById("disposable");
  var scope = document.getElementById("scope");
  var authWarning = document.getElementById("auth-warning");

  try {
    var stored = localStorage.getItem("theme");
    if (stored === "light" || stored === "contrast") {
      document.documentElement.setAttribute("data-theme", stored === "light" ? "light" : "dark");
    }
  } catch (err) { /* private mode */ }

  var DEFAULT_TEMPLATE = "http/misconfiguration/http-missing-security-headers.yaml";

  function safeTarget(value) {
    var raw = value.trim();
    if (!raw) return null;
    if (/\s/.test(raw)) return null;
    if (/^[a-z][a-z0-9+.-]*:\/\//i.test(raw) && !/^https?:\/\//i.test(raw)) return null;
    if (!/^https?:\/\//i.test(raw)) raw = "https://" + raw;
    var url;
    try {
      url = new URL(raw);
    } catch (err) {
      return null;
    }
    if (url.protocol !== "http:" && url.protocol !== "https:") return null;
    if (!url.hostname) return null;
    // The URL is written into a shell command. Reject anything that would
    // need more than single-quote escaping, and reject credentials.
    if (url.username || url.password) return null;
    if (/[\\"'`$\n\r]/.test(url.href)) return null;
    return url.href;
  }

  function safeTemplate(value) {
    var raw = value.trim();
    if (!raw) return null;
    if (!/^[A-Za-z0-9_./-]+$/.test(raw)) return null;
    if (raw.indexOf("://") !== -1) return null;
    if (raw.indexOf("..") !== -1) return null;
    return raw;
  }

  function quote(value) {
    return "'" + value + "'";
  }

  function build() {
    var safe = safeTarget(target.value);
    var custom = templateScope.value === "custom";
    var templateValue = custom ? template.value : DEFAULT_TEMPLATE;
    var safeTemplateValue = safeTemplate(templateValue);
    var allChecked = auth.checked && disposable.checked && scope.checked;
    var docker = runner.value === "docker";

    templateField.hidden = !custom;
    authWarning.classList.toggle("show", !allChecked);

    if (!safe) {
      command.textContent = target.value.trim()
        ? "Enter a valid http:// or https:// target URL without credentials."
        : "Enter an authorised target URL to generate a command.";
      copy.disabled = true;
      return;
    }

    if (!safeTemplateValue) {
      command.textContent = custom
        ? "Enter a valid template path or ID using letters, numbers, dots, slashes, underscores, or hyphens."
        : "Enter an authorised target URL to generate a command.";
      copy.disabled = true;
      return;
    }

    var parts = [];
    if (docker) {
      parts.push('docker run --rm -v "$PWD:/work:rw" -w /work projectdiscovery/nuclei:latest');
    } else {
      parts.push("nuclei");
    }
    parts.push("-u " + quote(safe));
    parts.push("-t " + quote(safeTemplateValue));
    if (severity.value) parts.push("-severity " + severity.value);
    parts.push("-rl " + rate.value);
    parts.push("-c " + concurrency.value);
    parts.push("-timeout " + timeout.value);
    parts.push("-jsonl");
    if (reportJsonl.checked) parts.push("-o nuclei-report.jsonl");
    if (omitRaw.checked) parts.push("-omit-raw");
    // Always on for lab safety: no OAST callback service and no update egress.
    parts.push("-no-interactsh");
    parts.push("-disable-update-check");

    command.textContent = parts.join(" ");
    copy.disabled = !allChecked;
  }

  function syncTemplateField() {
    build();
  }

  templateScope.addEventListener("change", syncTemplateField);

  [target, template, runner, severity, rate, concurrency, timeout, reportJsonl, omitRaw, auth, disposable, scope].forEach(function (element) {
    element.addEventListener("input", build);
    element.addEventListener("change", build);
  });

  copy.addEventListener("click", function () {
    var text = command.textContent;
    if (!text || copy.disabled) return;
    function done() {
      copyState.textContent = "Copied";
      window.setTimeout(function () { copyState.textContent = ""; }, 1800);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(fallback);
    } else {
      fallback();
    }
    function fallback() {
      var area = document.createElement("textarea");
      area.value = text;
      document.body.appendChild(area);
      area.select();
      try { document.execCommand("copy"); done(); } catch (err) { copyState.textContent = "Select and copy manually"; }
      document.body.removeChild(area);
    }
  });

  build();
})();
