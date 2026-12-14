"""Test-only stand-in for the openai package (never installed or used by the app). It pretends to be ARC with
scripted behaviour. Scenario comes from FAKE_ARC: ok, flaky, overbudget, empty, nomodel, vpn."""
import os, json, types

CALLS = []
TRIES = {}

class APIError(Exception):
    def __init__(self, msg, code, body):
        super().__init__(msg); self.status_code = code; self.body = body

def _ns(**k): return types.SimpleNamespace(**k)

class _Completions:
    def __init__(self, cl): self.cl = cl
    async def create(self, model, temperature, max_tokens, messages, timeout, **extra):
        sc = os.environ.get("FAKE_ARC", "ok")
        prompt = messages[-1]["content"]
        CALLS.append({"model": model, "max_tokens": max_tokens, "n_msgs": len(messages), "prompt": prompt[:80], "extra": extra})
        n = len(CALLS)
        if sc == "nomodel":
            raise APIError("Error code: 400", 400, {"error": {"message": f"Model not found: {model}"}})
        if sc == "vpn":
            raise APIError("Error code: 403", 403, {"detail": "API access is restricted to the VT Campus VPN"})
        key = id(messages); TRIES[key] = TRIES.get(key, 0) + 1
        if sc == "flaky" and TRIES[key] == 1:
            raise APIError("Error code: 429", 429, {"error": "Too many requests"})
        if sc == "flaky" and TRIES[key] == 2:
            raise APIError("Error code: 400", 400, {"error": f"backend '{model}' read timeout"})
        repairing = prompt.startswith("Your last reply") or prompt.startswith("PROGRAM OFFICE")
        if sc == "empty" and not repairing:
            text = ""
        elif sc == "overbudget" and not repairing:
            text = 'Take everything. {"bundle": ["F01","F02","F03","F04","F05","F06","F07","F08","F09","F10","F11","F12"]}'
        elif "Pose ONE focused question" in prompt:
            text = "What did your own tests show about F05 that the table does not?"
        elif "NEUTRAL recap" in prompt:
            text = "Members discussed F01 and F05. One member said F07 tested poorly."
        else:
            text = 'The team keeps the features its tests support. {"bundle": ["F01", "F05"]}'
        return _ns(model=model, choices=[_ns(message=_ns(content=text, reasoning_content="(thinking)"), finish_reason="stop")],
                   usage=_ns(prompt_tokens=900, completion_tokens=120))

class _Models:
    def list(self):
        async def gen():
            if os.environ.get("FAKE_ARC") == "vpn":
                raise APIError("Error code: 403", 403, {"detail": "API access is restricted to the VT Campus VPN"})
            for m in ["gpt-oss-120b-thinking-low", "GLM-5.3"]:
                yield _ns(id=m)
        return gen()

class AsyncOpenAI:
    def __init__(self, base_url, api_key, max_retries=0):
        assert base_url and api_key
        self.chat = _ns(completions=_Completions(self)); self.models = _Models()
