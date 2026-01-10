import os
import json
import httpx

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterClient:
    def __init__(self, api_key: str | None = None, model: str = "openai/gpt-4o-mini"):
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY is required")
        self.model = model

    async def chat(self, messages: list[dict], temperature: float = 0.7) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def solve_riddle(self, riddle: str, hints: list[str] | None = None) -> str:
        """Simple riddle solving - returns just the answer."""
        answer, _, _ = await self.solve_riddle_with_reasoning(riddle, hints)
        return answer

    async def solve_riddle_with_reasoning(
        self,
        riddle: str,
        hints: list[str] | None = None,
        category: str = "unknown",
        difficulty: str = "medium"
    ) -> tuple[str, str, float]:
        """Solve riddle with chain-of-thought reasoning.

        Returns:
            tuple: (answer, reasoning, confidence)
        """
        hints_text = ""
        if hints:
            hints_text = "\n\nHints provided:\n" + "\n".join(f"- {h}" for h in hints)

        category_strategy = {
            "wordplay": "Look for puns, homophones, or double meanings in words",
            "logic": "Use deductive reasoning, consider all constraints",
            "lateral_thinking": "Think outside the box, consider unusual interpretations",
            "math": "Look for numbers, counting patterns, or mathematical relationships",
            "nature": "Think about animals, plants, weather, or natural phenomena",
            "objects": "Consider everyday objects and their properties",
            "classic": "Consider traditional riddle patterns and common answers",
        }

        strategy = category_strategy.get(category, "Analyze carefully for patterns and wordplay")

        prompt = f"""You are an expert riddle solver. Solve this riddle step by step.

RIDDLE: {riddle}
{hints_text}

CATEGORY: {category}
STRATEGY: {strategy}
DIFFICULTY: {difficulty}

Think through this systematically:
1. Identify key words and phrases
2. Consider possible interpretations
3. Apply the category-specific strategy
4. Use hints if available
5. Arrive at your answer

Return ONLY a valid JSON object with this exact format:
{{"answer": "your final answer (single word or short phrase)", "reasoning": "your step-by-step thinking process (2-3 sentences)", "confidence": 0.0-1.0}}

Be concise but thorough in your reasoning."""

        response = await self.chat([{"role": "user", "content": prompt}], temperature=0.3)

        try:
            result = json.loads(response.strip())
            answer = result.get("answer", "").strip()
            reasoning = result.get("reasoning", "")
            confidence = float(result.get("confidence", 0.5))
            return answer, reasoning, min(1.0, max(0.0, confidence))
        except (json.JSONDecodeError, ValueError):
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group())
                    answer = result.get("answer", "").strip()
                    reasoning = result.get("reasoning", "")
                    confidence = float(result.get("confidence", 0.5))
                    return answer, reasoning, min(1.0, max(0.0, confidence))
                except (json.JSONDecodeError, ValueError):
                    pass

            # Fallback: return raw response as answer
            answer = response.strip().split('\n')[0][:50]
            return answer, "Could not parse structured reasoning", 0.3
