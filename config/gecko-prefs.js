// fsxsilicon: Wine Gecko preferences (copied into each wine_gecko\defaults\pref by setup and install).
// No JavaScript JIT. FSX shows HTML pages (Learning Center, navlog) through Gecko inside fsx.exe; with the JIT on and
// more than one FSX job-scheduler thread ([JobScheduler] AffinityMask), loading a flight crashes or exits most times
// under Wine + Rosetta. The pages are small, so the interpreter is fast enough.
pref("javascript.options.baselinejit", false);
pref("javascript.options.ion", false);
pref("javascript.options.asmjs", false);
pref("javascript.options.native_regexp", false);
