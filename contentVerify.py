# v1.0.0
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import json
import typing


class ContentVerify(gl.Contract):
    has_checked: bool
    content_url: str
    verification_rules: str
    submission_note: str

    approved: bool
    score: i32
    reason: str
    raw_result: str

    def __init__(self, content_url: str, verification_rules: str, submission_note: str):
        self.has_checked = False
        self.content_url = content_url
        self.verification_rules = verification_rules
        self.submission_note = submission_note

        self.approved = False
        self.score = i32(0)
        self.reason = "Not checked yet"
        self.raw_result = "PENDING"

    @gl.public.write
    def verify_content(self) -> typing.Any:
        if self.has_checked:
            raise gl.vm.UserError("Already checked")

        content_url = self.content_url
        verification_rules = self.verification_rules
        submission_note = self.submission_note

        prompt = f"""
You are reviewing an online content submission.

Content URL:
{content_url}

Verification rules:
{verification_rules}

Submission note:
{submission_note}

You must judge ONLY from the fetched web page content.
Do not use outside knowledge.

Return JSON only in this exact shape:
{{
  "approved": true,
  "score": 8,
  "reason": "short direct reason"
}}

Rules:
- approve only if the fetched content appears real, relevant, and reasonably aligned with the verification rules
- reject if it appears empty, irrelevant, spammy, plagiarized-looking, broken, or clearly fails the rules
- score must be an integer from 0 to 10
- reason must be short and direct
"""

        def leader_fn():
            web_data = gl.nondet.web.render(content_url, mode="text")
            result = gl.nondet.exec_prompt(
                prompt + "\n\nFetched content page:\n" + str(web_data)
            )

            cleaned = str(result).replace("```json", "").replace("```", "").strip()

            try:
                parsed = json.loads(cleaned)
            except:
                parsed = {
                    "approved": False,
                    "score": 0,
                    "reason": "Invalid model output",
                }

            if "approved" not in parsed:
                parsed["approved"] = False
            if "score" not in parsed:
                parsed["score"] = 0
            if "reason" not in parsed:
                parsed["reason"] = "No reason provided"

            try:
                parsed["score"] = int(parsed["score"])
            except:
                parsed["score"] = 0

            if parsed["score"] < 0:
                parsed["score"] = 0
            if parsed["score"] > 10:
                parsed["score"] = 10

            parsed["approved"] = bool(parsed["approved"])
            parsed["reason"] = str(parsed["reason"]).strip()

            return parsed

        def validator_fn(leaders_res) -> bool:
            if not isinstance(leaders_res, gl.vm.Return):
                return False

            my_result = leader_fn()
            leader_data = leaders_res.calldata

            if not isinstance(leader_data, dict):
                return False

            if "approved" not in leader_data or "score" not in leader_data or "reason" not in leader_data:
                return False

            if my_result["approved"] != bool(leader_data["approved"]):
                return False

            try:
                leader_score = int(leader_data["score"])
            except:
                return False

            if abs(my_result["score"] - leader_score) > 2:
                return False

            my_reason = str(my_result["reason"]).strip().lower()
            leader_reason = str(leader_data["reason"]).strip().lower()

            if my_reason == "" or leader_reason == "":
                return False

            return True

        result = gl.vm.run_nondet_unsafe(leader_fn, validator_fn)

        self.has_checked = True
        self.approved = result["approved"]
        self.score = i32(result["score"])
        self.reason = result["reason"]
        self.raw_result = json.dumps(result, sort_keys=True)

        return result

    @gl.public.view
    def get_verification_data(self) -> dict[str, typing.Any]:
        return {
            "approved": self.approved,
            "score": self.score,
            "reason": self.reason,
            "has_checked": self.has_checked,
            "content_url": self.content_url,
            "verification_rules": self.verification_rules,
            "submission_note": self.submission_note,
            "raw_result": self.raw_result,
        }