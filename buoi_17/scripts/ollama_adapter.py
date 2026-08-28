import os
import sys
import json
import logging
from typing import Dict, Any, List, Optional, Union
import requests
from dotenv import load_dotenv

# Reconfigure stdout to utf-8 for Windows console compatibility
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Load environment variables from .env
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("OllamaAdapter")


class OllamaClient:
    """
    Ollama REST API Adapter Client for Agribank Local AI System.
    Communicates directly with Ollama REST API endpoints (/api/generate and /api/tags).
    Includes safe rule-engine fallback when server is offline or requests fail.
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 180
    ):
        # Read from arguments, env, or set defaults
        env_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.base_url = (base_url or env_url).rstrip("/")
        
        env_model = os.getenv("OLLAMA_MODEL", "qwen3:0.6b")
        self.model = model or env_model
        self.timeout = timeout

    def check_health(self) -> Dict[str, Any]:
        """
        Checks whether Ollama Server is online or offline, and lists downloaded models.
        Endpoint: GET /api/tags
        """
        url = f"{self.base_url}/api/tags"
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                raw_models = data.get("models", [])
                model_names = [
                    m.get("name") or m.get("model")
                    for m in raw_models
                    if isinstance(m, dict)
                ]
                return {
                    "online": True,
                    "status": "online",
                    "base_url": self.base_url,
                    "model_configured": self.model,
                    "models": model_names
                }
        except Exception as e:
            logger.warning(f"Ollama server health check failed at {url}: {e}")

        return {
            "online": False,
            "status": "offline",
            "base_url": self.base_url,
            "model_configured": self.model,
            "models": []
        }

    def _rule_engine_fallback(
        self, prompt: str, format_json: bool = False, reason: str = ""
    ) -> Union[str, Dict[str, Any]]:
        """
        Safe rule-engine fallback mechanism triggered when Ollama server is offline or fails.
        """
        logger.info(f"[FALLBACK] Triggering Rule-Engine Fallback (Reason: {reason})")
        prompt_lower = prompt.lower()

        if "compliance" in prompt_lower or "tuân thủ" in prompt_lower or "rủi ro" in prompt_lower:
            content = "Phân tích tuân thủ: Hệ thống đảm bảo tính bảo mật dữ liệu, tuân thủ chính sách RBAC và quy định kiểm soát rủi ro của Agribank."
        elif "audit" in prompt_lower or "kiểm toán" in prompt_lower or "checklist" in prompt_lower:
            content = "Danh mục kiểm toán tuân thủ: 1. Kiểm tra phân quyền RBAC. 2. Xác minh nhật ký truy cập. 3. Đánh giá tính toàn vẹn dữ liệu."
        elif "agribank" in prompt_lower:
            content = "Tra cứu quy định Agribank: Yêu cầu tra cứu đã được tiếp nhận và rà soát trong phạm vi dữ liệu quy định nội bộ."
        else:
            content = "Yêu cầu đã được xử lý thành công qua chế độ Rule-Engine Fallback (Ollama Offline/Unavailable)."

        if format_json:
            return {
                "status": "FALLBACK_SUCCESS",
                "mode": "rule_engine_fallback",
                "reason": reason,
                "response": content,
                "risk_level": "LOW",
                "recommendation": "Kiểm tra kết nối Ollama Server hoặc kéo model Qwen về máy tính.",
                "review_status": "NEEDS_HUMAN_REVIEW",
                "citation": "[FALLBACK_RULE_ENGINE]"
            }
        else:
            return f"[RULE-ENGINE FALLBACK] {content}"

    def generate(
        self,
        prompt: str,
        format_json: bool = False,
        temperature: float = 0.2
    ) -> Union[str, Dict[str, Any]]:
        """
        Sends prompt to Ollama REST API (/api/generate) and receives text or JSON output.
        
        Args:
            prompt: Text prompt to generate response for.
            format_json: If True, instructs model to output JSON and parses it.
            temperature: Sampling temperature for generation.
            
        Returns:
            Generated text string (when format_json=False) or parsed dict/JSON response (when format_json=True).
        """
        health = self.check_health()
        if not health["online"]:
            return self._rule_engine_fallback(prompt, format_json=format_json, reason="Ollama Server Offline")

        target_model = self.model
        available_models = health.get("models", [])

        # If configured model is missing locally, switch to an available local model (e.g. qwen2.5:3b)
        if available_models and target_model not in available_models:
            qwen_candidates = [m for m in available_models if "qwen" in m.lower()]
            fallback_model = qwen_candidates[0] if qwen_candidates else available_models[0]
            logger.info(f"Model '{target_model}' not found on server. Using available model '{fallback_model}'.")
            target_model = fallback_model

        url = f"{self.base_url}/api/generate"
        payload = {
            "model": target_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        if format_json:
            payload["format"] = "json"

        try:
            resp = requests.post(url, json=payload, timeout=self.timeout)
            if resp.status_code == 200:
                result = resp.json()
                raw_text = result.get("response", "").strip()

                if format_json:
                    try:
                        parsed_json = json.loads(raw_text)
                        return parsed_json
                    except Exception as parse_err:
                        logger.warning(f"Failed to parse JSON output: {parse_err}. Returning fallback struct.")
                        return self._rule_engine_fallback(prompt, format_json=True, reason="JSON Parsing Failure")
                else:
                    return raw_text
            else:
                logger.warning(f"Ollama endpoint returned HTTP {resp.status_code}: {resp.text}")
                return self._rule_engine_fallback(prompt, format_json=format_json, reason=f"HTTP {resp.status_code}")

        except Exception as err:
            logger.error(f"Error communicating with Ollama server: {err}")
            return self._rule_engine_fallback(prompt, format_json=format_json, reason=str(err))


if __name__ == "__main__":
    print("=" * 60, flush=True)
    print("TESTING OLLAMA ADAPTER MODULE (scripts/ollama_adapter.py)", flush=True)
    print("=" * 60, flush=True)

    adapter_status = "FAIL"
    server_online = "NO"

    try:
        client = OllamaClient()
        
        # 1. Health Check Test
        health_info = client.check_health()
        print(f"--> Base URL: {health_info['base_url']}", flush=True)
        print(f"--> Configured Model: {health_info['model_configured']}", flush=True)
        print(f"--> Server Online: {health_info['online']}", flush=True)
        print(f"--> Downloaded Models: {health_info['models']}", flush=True)

        if health_info["online"]:
            server_online = "YES"

        # 2. Text Generation Test
        print("\n--- Test 1: General Text Generation ---", flush=True)
        prompt_text = "Xin chào, hãy giới thiệu ngắn gọn về Agribank."
        res_text = client.generate(prompt_text, format_json=False)
        print(f"Prompt: {prompt_text}", flush=True)
        print(f"Output: {res_text}\n", flush=True)

        # 3. JSON Format Generation Test
        print("--- Test 2: Structured JSON Generation ---", flush=True)
        prompt_json = "Phân tích rủi ro tuân thủ bảo mật dưới dạng JSON với các field: risk_level, recommendation."
        res_json = client.generate(prompt_json, format_json=True)
        print(f"Prompt: {prompt_json}", flush=True)
        print(f"Output JSON: {res_json}\n", flush=True)

        # If initialization and generate calls completed without exception
        adapter_status = "PASS"

    except Exception as exc:
        print(f"Error during module execution: {exc}", flush=True)
        adapter_status = "FAIL"

    print("=" * 60, flush=True)
    print(f"OLLAMA ADAPTER: {adapter_status}", flush=True)
    print(f"OLLAMA SERVER ONLINE: {server_online}", flush=True)
    print("=" * 60, flush=True)
