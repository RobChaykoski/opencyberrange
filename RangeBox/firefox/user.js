// RangeBox Firefox defaults.
//
// userChrome.css only loads when this pref is true. The stylesheet hides the
// sandbox infobar that MOZ_DISABLE_CONTENT_SANDBOX=1 produces; see
// SECURITY-MODEL.md for why the sandbox is off and chrome/userChrome.css for
// the selector.
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);

// Do not add a second bar asking whether Firefox should be the default
// browser; the desktop has exactly one browser.
user_pref("browser.shell.checkDefaultBrowser", false);

// The container has no route to the internet and the platform collects its own
// evidence, so browser telemetry has nothing to send. Turning it off also
// removes the first-run "Choose What I Share" bar.
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("browser.aboutwelcome.enabled", false);

// The pref that controls the unprivileged-namespaces notice. It is dismissible
// anyway, but setting it here keeps the first window clean.
user_pref("security.sandbox.warn_unprivileged_namespaces", false);
