from .providers import OpenAICompatibleProvider, ProviderError

class Router:
    def __init__(self, config):
        self.config = config
        self.local = OpenAICompatibleProvider(config.local_base_url, config.local_model, timeout=config.timeout, name="local")
        self.cloud = OpenAICompatibleProvider(config.cloud_base_url, config.cloud_model, api_key=config.cloud_api_key, timeout=config.timeout, name="cloud")

    def chat(self, messages):
        if self.config.mode == "local":
            return self.local.chat(messages)
        if self.config.mode == "cloud":
            return self.cloud.chat(messages)
        try:
            return self.local.chat(messages)
        except ProviderError as exc:
            if not self.config.cloud_api_key:
                raise ProviderError(f"Local provider unavailable and no cloud key configured: {exc}") from exc
            return self.cloud.chat(messages)
