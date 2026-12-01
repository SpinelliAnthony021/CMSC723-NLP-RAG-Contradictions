
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


class Pipeline:
    def __init__(self, model_name, max_toks, temp):
        self.model_name = model_name
        self.max_toks = max_toks
        self.temp = temp

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype="auto",
            device_map="auto",
            token=False,
        )

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            token=False,
        )

        self.model.eval()

    def response(self, messages):
        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )

        inputs = self.tokenizer(
            [text],
            return_tensors="pt",
            add_special_tokens=False,
        ).to(self.model.device)

        generation_config = {
            "max_new_tokens": self.max_toks,
            "do_sample": self.temp > 0,
        }

        if self.temp > 0:
            generation_config["temperature"] = self.temp

        with torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                **generation_config,
            )

        response = self.tokenizer.decode(
            outputs[0][inputs.input_ids.shape[1]:],
            skip_special_tokens=True,
        )

        return response.strip()

    def respond(self, data):
        for prompt in data:
            yield {
                **prompt,
                "model": self.model_name,
                "temperature": self.temp,
                "max_new_tokens": self.max_toks,
                "enable_thinking": False,
                "response": self.response(prompt["messages"]),
            }