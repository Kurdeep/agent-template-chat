import json
import os
import urllib.error
import urllib.request

from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.session import Session
from bedrock_agentcore.runtime import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

GATEWAY_URL = os.environ["GATEWAY_URL"]  # .../teams/<team>/invoke, set by Terraform
REGION = os.environ.get("AWS_REGION", "us-west-2")
SYSTEM_PROMPT = os.environ.get("SYSTEM_PROMPT", "You are a helpful internal assistant.")


def call_gateway(prompt: str):
    """The agent never calls Bedrock directly; it only calls the platform gateway."""
    body = json.dumps({"prompt": prompt, "system": SYSTEM_PROMPT})
    signed = AWSRequest(method="POST", url=GATEWAY_URL, data=body,
                        headers={"Content-Type": "application/json"})
    SigV4Auth(Session().get_credentials(), "execute-api", REGION).add_auth(signed)
    req = urllib.request.Request(GATEWAY_URL, data=body.encode(),
                                 headers=dict(signed.headers), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


@app.entrypoint
def invoke(payload):
    status, data = call_gateway(payload.get("prompt", ""))
    if status == 200:
        return {"answer": data["answer"], "usage": data["usage"]}
    return {"error": data.get("error") or data.get("message"), "status": status,
            "detail": data.get("message") or data.get("detail")}


if __name__ == "__main__":
    app.run()
