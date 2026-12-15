import requests

class ProviderError(RuntimeError):
    pass

class OpenAICompatibleProvider:
    def __init__(self, base_url, model, api_key="", timeout=90, name="provider"):
        self.base_url, self.model = base_url.rstrip("/"), model
        self.api_key, self.timeout, self.name = api_key, timeout, name

    def chat(self, messages):
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json={"model": self.model, "messages": messages, "temperature": 0.7},
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except (requests.RequestException, ValueError, KeyError, IndexError) as exc:
            raise ProviderError(f"{self.name} request failed: {exc}") from exc
