from langchain.chat_models import init_chat_model

from agent_core import settings

MODEL_TIMEOUT_SECONDS = 60
MODEL_MAX_RETRIES = 2

model = init_chat_model(settings.MODEL, timeout=MODEL_TIMEOUT_SECONDS, max_retries=MODEL_MAX_RETRIES)
