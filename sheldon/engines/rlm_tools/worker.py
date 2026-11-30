"""The subprocess that runs one Recursive Language Model call with the task's tools.

Run by the `rlm_tools` engine under the benchmark's sandbox and network jail,
with the python that holds the `rlms` package. It imports nothing from
`sheldon`: the repository is not mounted. The tools are the functions of
`sheldon_probes.py`, which the engine wrote into the working directory; each
one calls back to the harness, where the probe runs and is recorded.

    worker.py <job.json> <result.json>
"""

from __future__ import annotations

import json
import select
import sys
import time
import traceback


def steady_sleep() -> None:
    """Keep `time.sleep` working under a faked clock.

    A benchmark that fakes the clock preloads libfaketime into everything in
    the sandbox, this process included, and under it `time.sleep` can fail
    outright (`OSError: Invalid argument`). Nothing here sleeps on purpose, but
    the model client does between retries, so one slow reply from the endpoint
    ended the whole call. A wait on `select` is not affected; it replaces
    `time.sleep` only where the real one does not work.
    """
    try:
        time.sleep(0.001)
    except OSError:
        time.sleep = lambda seconds: select.select([], [], [], max(0.0, seconds)) and None


def main() -> int:
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    result: dict = {"response": "", "error": None}
    steady_sleep()
    try:
        sys.path.insert(0, job["work"])
        import sheldon_probes  # noqa: PLC0415 - written per call, beside this run
        from rlm import RLM  # noqa: PLC0415 - imported inside the sandbox only
        from rlm.logger import RLMLogger  # noqa: PLC0415

        tools = {}
        for t in job["tools"]:
            fn = getattr(sheldon_probes, t["name"], None)
            if fn is not None:
                tools[t["name"]] = {"tool": fn, "description": t["description"]}
        kwargs = {
            "backend": "openai",
            "backend_kwargs": {
                "model_name": job["model"],
                "base_url": job["base_url"],
                "api_key": job["api_key"],
            },
            # RLM's `local` REPL runs the model's code in this process; the
            # sandbox this process runs in is what contains it.
            "environment": "local",
            "max_depth": job["max_depth"],
            "max_iterations": job["max_iterations"],
            "max_timeout": job["max_timeout"],
            "max_concurrent_subcalls": job["max_concurrent_subcalls"],
            "custom_tools": tools,
            "logger": RLMLogger(log_dir=job["log_dir"]),
        }
        if job.get("system_note"):
            # Appended to RLM's own system prompt, never in place of it: that
            # prompt is what tells the model the REPL and its functions exist.
            from rlm.utils.prompts import RLM_SYSTEM_PROMPT  # noqa: PLC0415

            kwargs["custom_system_prompt"] = RLM_SYSTEM_PROMPT + "\n\n" + job["system_note"]
        started = time.time()
        out = RLM(**kwargs).completion(job["context"], root_prompt=job["root_prompt"])
        result["response"] = out.response or ""
        result["seconds"] = round(time.time() - started, 1)
    except BaseException as e:  # noqa: BLE001 - reported, not raised: the engine reads the file
        result["error"] = f"{type(e).__name__}: {e}"
        result["traceback"] = traceback.format_exc()[-4000:]
    with open(sys.argv[2], "w", encoding="utf-8") as fh:
        json.dump(result, fh)
    return 0


if __name__ == "__main__":
    sys.exit(main())
