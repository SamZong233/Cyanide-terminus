#!/usr/bin/env python3
"""Kernel access and tools started outside the queue run get a chain log too."""
import pathlib
CY = pathlib.Path(__file__).resolve().parents[2] / "Cyanide"
S = (CY / "SettingsViewController.m").read_text(encoding="utf-8")
L = (CY / "LogTextView.m").read_text(encoding="utf-8")

def body(text, start):
    i = text.index(start)
    return text[i:text.index("\n}\n", i)]

run = body(S, "static void settings_run_exploit_with_log_confirmed(")
order = [run.index(x) for x in ('settings_try_claim_actions_lock("Run Exploit"', "log_session_begin_if_none()",
                                "Getting kernel access", "@finally", "if (openedLog) log_session_run_finished()",
                                "settings_release_actions_lock()")]
assert order == sorted(order)

tool = body(S, "- (void)runOneShotTweakNamed:")
order = [tool.index(x) for x in ("log_session_begin_if_none()", "work();", "if (openedLog) log_session_run_finished()",
                                 "settings_post_actions_complete_async(")]
assert order == sorted(order)

# An open session is kept; the check looks at the file, since the path outlives a closed tail.
begin = body(L, "BOOL log_session_begin_if_none(void)")
assert "log_file != NULL" in begin and "log_file_path_c" not in begin
assert begin.index("if (open) return NO;") < begin.index("log_session_begin();")
assert "log_session_end" not in begin
assert S.count(" log_session_begin();") == 1      # the queue run still starts its own file
print("chain log tools ok")
